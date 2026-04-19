import uuid
import os
from collections import Counter
from typing import List, Optional

import sqlalchemy as sa
from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, field_validator
from sqlmodel import Session, select

from config import config
from database import get_session
from models import Bills, Menu, Orders, Restaurants, Users
from routes.ai import (
    PROMO_MAX_CHARS,
    PROMO_MAX_WORDS,
    PROMO_MAX_TOKENS,
    PROMO_MODEL,
    _build_fallback_sms,
    _get_openai_client,
    _is_quota_error,
    _normalize_sms_text,
    _raise_openai_unavailable,
    _rewrite_sms_to_word_limit,
    _send_sms_via_twilio,
    try_delete_menu_embedding,
    try_upsert_menu_embedding,
)
from security import decode_access_token

router = APIRouter(prefix="/manager", tags=["manager"])


# ─── Auth guard ───────────────────────────────────────────────────────────────

def require_manager(request: Request) -> dict:
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    payload = decode_access_token(token)
    if not payload or payload.get("role") not in ("admin", "manager"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Manager access required")
    return payload


def require_manager_only(request: Request) -> dict:
    payload = require_manager(request)
    if payload.get("role") != "manager":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Manager-only feature")
    return payload


def _get_manager_user(payload: dict, session: Session) -> Users:
    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid token payload")

    try:
        manager_id = uuid.UUID(str(user_id))
    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid user id in token")

    manager = session.get(Users, manager_id)
    if not manager:
        raise HTTPException(status_code=401, detail="Manager account not found")
    if not manager.restaurant_id:
        raise HTTPException(status_code=400, detail="Manager is not assigned to a restaurant")

    return manager


def _digits_only(value: str) -> str:
    return "".join(ch for ch in value if ch.isdigit())


def _normalize_destination_phone(raw_phone: str) -> str:
    """Return E.164-compatible number for Twilio send.

    For this project demo, 10-digit numbers are treated as India mobile numbers.
    """
    digits = _digits_only(raw_phone)
    if not digits:
        raise HTTPException(status_code=400, detail="Phone number is required")

    if digits.startswith("91") and len(digits) == 12:
        return f"+{digits}"

    if len(digits) == 10:
        return f"+91{digits}"

    if raw_phone.strip().startswith("+"):
        return raw_phone.strip()

    raise HTTPException(status_code=400, detail="Invalid phone format. Use 10-digit number or +<countrycode><number>.")


def _phone_lookup_candidates(raw_phone: str) -> list[str]:
    """Generate common DB representations for order-history lookup."""
    digits = _digits_only(raw_phone)
    if not digits:
        return []

    candidates = {raw_phone.strip(), digits}
    if len(digits) == 10:
        candidates.add(f"+91{digits}")
        candidates.add(f"91{digits}")
    if digits.startswith("91") and len(digits) == 12:
        candidates.add(f"+{digits}")
        candidates.add(digits[2:])

    return [c for c in candidates if c]


# ─── Schemas ──────────────────────────────────────────────────────────────────

class RawMaterial(BaseModel):
    name: str
    quantity: str


class MenuItemCreate(BaseModel):
    restaurant_id: uuid.UUID
    name: str
    description: Optional[str] = None
    price: float
    is_available: bool = True
    image_base64: str = ""
    raw_materials: Optional[List[RawMaterial]] = None

    @field_validator("price")
    @classmethod
    def price_must_be_positive(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("Price must be greater than 0")
        return v


class MenuItemUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    is_available: Optional[bool] = None
    image_base64: Optional[str] = None
    raw_materials: Optional[List[RawMaterial]] = None

    @field_validator("price")
    @classmethod
    def price_must_be_positive(cls, v: Optional[float]) -> Optional[float]:
        if v is not None and v <= 0:
            raise ValueError("Price must be greater than 0")
        return v


# ─── Menu CRUD ────────────────────────────────────────────────────────────────

@router.get("/menu")
def list_menu(
    restaurant_id: uuid.UUID,
    include_unavailable: bool = False,
    session: Session = Depends(get_session),
    _: dict = Depends(require_manager),
):
    """
    Returns all non-deleted menu items for a restaurant.
    Pass ?include_unavailable=true to also fetch unavailable items.
    """
    query = select(Menu).where(
        Menu.restaurant_id == restaurant_id,
        Menu.is_deleted == False,  # noqa: E712
    )
    if not include_unavailable:
        query = query.where(Menu.is_available == True)  # noqa: E712

    items = session.exec(query.order_by(Menu.name)).all()
    return items


@router.get("/menu/{item_id}")
def get_menu_item(
    item_id: uuid.UUID,
    session: Session = Depends(get_session),
    _: dict = Depends(require_manager),
):
    item = session.get(Menu, item_id)
    if not item or item.is_deleted:
        raise HTTPException(status_code=404, detail="Menu item not found")
    return item


@router.post("/menu", status_code=status.HTTP_201_CREATED)
def create_menu_item(
    payload: MenuItemCreate,
    session: Session = Depends(get_session),
    _: dict = Depends(require_manager),
):
    data = payload.model_dump()
    # Convert RawMaterial objects → plain dicts for JSONB storage
    if data.get("raw_materials"):
        data["raw_materials"] = [rm for rm in data["raw_materials"]]

    item = Menu(**data)
    session.add(item)
    session.commit()
    session.refresh(item)

    # Best-effort incremental indexing: do not block menu creation on quota/errors.
    try_upsert_menu_embedding(
        session,
        menu_id=item.id,
        restaurant_id=item.restaurant_id,
        dish_name=item.name,
    )

    return item


@router.put("/menu/{item_id}")
def update_menu_item(
    item_id: uuid.UUID,
    payload: MenuItemUpdate,
    session: Session = Depends(get_session),
    _: dict = Depends(require_manager),
):
    item = session.get(Menu, item_id)
    if not item or item.is_deleted:
        raise HTTPException(status_code=404, detail="Menu item not found")

    update_data = payload.model_dump(exclude_unset=True)

    # Convert RawMaterial objects → plain dicts for JSONB storage
    if "raw_materials" in update_data and update_data["raw_materials"] is not None:
        update_data["raw_materials"] = [
            rm if isinstance(rm, dict) else rm.model_dump()
            for rm in update_data["raw_materials"]
        ]

    for k, v in update_data.items():
        setattr(item, k, v)

    session.add(item)
    session.commit()
    session.refresh(item)

    # Re-embed only when dish name changes, since embeddings are name-based.
    if "name" in update_data:
        try_upsert_menu_embedding(
            session,
            menu_id=item.id,
            restaurant_id=item.restaurant_id,
            dish_name=item.name,
        )

    return item


@router.delete("/menu/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_menu_item(
    item_id: uuid.UUID,
    session: Session = Depends(get_session),
    _: dict = Depends(require_manager),
):
    """Soft-delete — sets is_deleted = True, never removes the row."""
    item = session.get(Menu, item_id)
    if not item or item.is_deleted:
        raise HTTPException(status_code=404, detail="Menu item not found")

    item.is_deleted = True
    session.add(item)
    session.commit()

    # Keep vector store in sync after soft-delete.
    try_delete_menu_embedding(session, menu_id=item.id)


@router.patch("/menu/{item_id}/toggle-availability")
def toggle_availability(
    item_id: uuid.UUID,
    session: Session = Depends(get_session),
    _: dict = Depends(require_manager),
):
    """Quickly flip is_available without a full PUT."""
    item = session.get(Menu, item_id)
    if not item or item.is_deleted:
        raise HTTPException(status_code=404, detail="Menu item not found")

    item.is_available = not item.is_available
    session.add(item)
    session.commit()
    session.refresh(item)
    return {"id": str(item.id), "is_available": item.is_available}


# ─── Past Orders (view-only) ──────────────────────────────────────────────────

@router.get("/orders/{restaurant_id}")
def get_past_orders(
    restaurant_id: uuid.UUID,
    limit: int = 50,
    session: Session = Depends(get_session),
    _: dict = Depends(require_manager),
):
    """Returns all orders for the restaurant, latest first."""
    rows = session.exec(
        select(Orders, Menu.name, Menu.price)
        .join(Menu, Menu.id == Orders.menu_id)
        .where(Orders.restaurant_id == restaurant_id)
        .order_by(Orders.created_at.desc())
        .limit(limit)
    ).all()

    return [
        {
            "id":             str(r.Orders.id),
            "menu_name":      r.name,
            "price":          r.price,
            "quantity":       r.Orders.quantity,
            "amount":         r.price * r.Orders.quantity,
            "table_no":       r.Orders.table_no,
            "status":         r.Orders.status,
            "customer_ph_no": r.Orders.customer_ph_no,
            "order_group_id": str(r.Orders.order_group_id) if r.Orders.order_group_id else None,
            "created_at":     str(r.Orders.created_at),
        }
        for r in rows
    ]


# ─── Bills (view-only) ────────────────────────────────────────────────────────

@router.get("/bills/{restaurant_id}")
def get_bills(
    restaurant_id: uuid.UUID,
    limit: int = 50,
    session: Session = Depends(get_session),
    _: dict = Depends(require_manager),
):
    """
    Returns all bills for the restaurant joined with order info, latest first.
    Bills are linked to orders via bills.order_id → orders.id.
    """
    rows = session.exec(
        select(Bills, Orders.table_no, Orders.customer_ph_no,
               Orders.order_group_id, Orders.created_at.label("order_created_at"))
        .join(Orders, Orders.id == Bills.order_id)
        .where(Orders.restaurant_id == restaurant_id)
        .order_by(Bills.created_at.desc())
        .limit(limit)
    ).all()

    return [
        {
            "id":               str(r.Bills.id),
            "created_at":       str(r.Bills.created_at),
            "total_amount":     float(r.Bills.total_amount),
            "tax_amount":       float(r.Bills.tax_amount),
            "discount_amount":  float(r.Bills.discount_amount) if r.Bills.discount_amount else 0,
            "final_amount":     float(r.Bills.final_amount),
            "payment_method":   r.Bills.payment_method,
            "payment_status":   r.Bills.payment_status,
            "order_id":         str(r.Bills.order_id),
            "table_no":         r.table_no,
            "customer_ph_no":   r.customer_ph_no,
            "order_group_id":   str(r.order_group_id) if r.order_group_id else None,
        }
        for r in rows
    ]

# ─── Dashboard stats ──────────────────────────────────────────────────────────

@router.get("/dashboard/{restaurant_id}")
def get_dashboard_stats(
    restaurant_id: uuid.UUID,
    days: int = 30,
    session: Session = Depends(get_session),
    _: dict = Depends(require_manager),
):
    """
    Returns all stats needed for the manager dashboard:
    - daily revenue + orders (last N days)
    - top selling items (by qty)
    - order status breakdown
    - total revenue & orders
    """
    from datetime import date, timedelta
    from sqlalchemy import cast, func, Date as SADate

    cutoff = date.today() - timedelta(days=days)

    # Daily revenue + orders
    daily_rows = session.exec(
        select(
            cast(Orders.created_at, SADate).label("day"),
            func.count(Orders.id).label("orders"),
            func.coalesce(func.sum(Orders.quantity * Menu.price), 0).label("revenue"),
        )
        .join(Menu, Menu.id == Orders.menu_id)
        .where(
            Orders.restaurant_id == restaurant_id,
            Orders.created_at >= cutoff,
            Menu.is_deleted == False,          # noqa: E712
        )
        .group_by("day")
        .order_by("day")
    ).all()

    # Top selling items
    top_items = session.exec(
        select(
            Menu.name,
            func.sum(Orders.quantity).label("qty_sold"),
            func.sum(Orders.quantity * Menu.price).label("revenue"),
        )
        .join(Orders, Orders.menu_id == Menu.id)
        .where(
            Orders.restaurant_id == restaurant_id,
            Orders.created_at >= cutoff,
            Menu.is_deleted == False,          # noqa: E712
        )
        .group_by(Menu.id, Menu.name)
        .order_by(func.sum(Orders.quantity).desc())
        .limit(8)
    ).all()

    # Order status breakdown
    status_rows = session.exec(
        select(Orders.status, func.count(Orders.id).label("count"))
        .where(
            Orders.restaurant_id == restaurant_id,
            Orders.created_at >= cutoff,
        )
        .group_by(Orders.status)
    ).all()

    # Totals
    total_revenue = sum(float(r.revenue) for r in daily_rows)
    total_orders  = sum(r.orders for r in daily_rows)

    return {
        "total_revenue": round(total_revenue, 2),
        "total_orders":  total_orders,
        "daily": [
            {"date": str(r.day), "orders": r.orders, "revenue": float(r.revenue)}
            for r in daily_rows
        ],
        "top_items": [
            {"name": r.name, "qty_sold": int(r.qty_sold), "revenue": float(r.revenue)}
            for r in top_items
        ],
        "status_breakdown": [
            {"status": r.status, "count": r.count}
            for r in status_rows
        ],
    }


# ─── Manager Marketing Campaigns ─────────────────────────────────────────────

class ManagerMarketingPreviewRequest(BaseModel):
    phone: str


class ManagerMarketingPreviewResponse(BaseModel):
    phone: str
    restaurant_id: str
    restaurant_name: str
    order_count: int
    top_dishes: list[str]
    generated_message: str
    max_chars: int


class ManagerMarketingSendRequest(BaseModel):
    phone: str


class ManagerMarketingSendResponse(BaseModel):
    phone: str
    restaurant_id: str
    sent: bool
    provider: str
    generated_message: str


class ManagerBroadcastPreviewRequest(BaseModel):
    brief: str

    @field_validator("brief")
    @classmethod
    def brief_must_not_be_empty(cls, value: str) -> str:
        normalized = " ".join(value.split())
        if not normalized:
            raise ValueError("Campaign brief is required")
        return normalized


class ManagerBroadcastPreviewResponse(BaseModel):
    brief: str
    generated_message: str
    recipients: list[str]
    recipient_count: int
    min_words: int
    max_words: int


class ManagerBroadcastSendRequest(BaseModel):
    brief: str


class ManagerBroadcastSendResponse(BaseModel):
    sent: bool
    provider: str
    sent_count: int
    recipients: list[str]
    generated_message: str


BROADCAST_MIN_WORDS = 10
BROADCAST_MAX_WORDS = 15


def _count_words(message: str) -> int:
    normalized = " ".join(message.split())
    if not normalized:
        return 0
    return len(normalized.split(" "))


def _coerce_to_word_window(message: str, *, min_words: int, max_words: int) -> str:
    normalized = _normalize_sms_text(message)
    words = normalized.split(" ") if normalized else []

    if len(words) > max_words:
        normalized = " ".join(words[:max_words]).rstrip(".,;:!?") + "."
    elif len(words) < min_words:
        filler = ["Visit", "today", "and", "enjoy", "this", "limited-time", "offer", "now"]
        merged = list(words)
        idx = 0
        while len(merged) < min_words and idx < len(filler):
            merged.append(filler[idx])
            idx += 1
        normalized = " ".join(merged)

    return _normalize_sms_text(normalized)


def _rewrite_sms_to_broadcast_window(*, client, message: str) -> str:
    prompt = (
        f"Rewrite this as exactly one sentence between {BROADCAST_MIN_WORDS} and {BROADCAST_MAX_WORDS} words. "
        "Keep it promotional, plain ASCII, and include a clear call to action. "
        f"Original message: {message}"
    )
    try:
        completion = client.chat.completions.create(
            model=PROMO_MODEL,
            messages=[
                {"role": "system", "content": "You rewrite restaurant SMS copy under strict word limits."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
            max_completion_tokens=min(PROMO_MAX_TOKENS, 50),
        )
        rewritten = completion.choices[0].message.content or ""
        return rewritten.strip() or message
    except Exception:
        return message


def _build_broadcast_fallback_message(brief: str) -> str:
    brief_words = [w for w in " ".join(brief.split()).split(" ") if w]
    brief_snippet = " ".join(brief_words[:4]) if brief_words else "today"
    candidate = f"Special offer: {brief_snippet}. Visit today and enjoy this limited-time deal now."
    return _coerce_to_word_window(
        candidate,
        min_words=BROADCAST_MIN_WORDS,
        max_words=BROADCAST_MAX_WORDS,
    )


def _generate_broadcast_message_from_brief(brief: str) -> str:
    clean_brief = " ".join(brief.split())
    prompt = (
        f"Create one restaurant marketing SMS between {BROADCAST_MIN_WORDS} and {BROADCAST_MAX_WORDS} words. "
        f"Manager campaign brief: {clean_brief}. "
        "Use plain ASCII only, no emojis, and include a clear action to order now."
    )

    client = _get_openai_client()
    try:
        completion = client.chat.completions.create(
            model=PROMO_MODEL,
            messages=[
                {"role": "system", "content": "You write concise restaurant marketing SMS copy."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.6,
            max_completion_tokens=min(PROMO_MAX_TOKENS, 50),
        )
        generated_raw = completion.choices[0].message.content or ""
        generated = _normalize_sms_text(generated_raw)
        if not (BROADCAST_MIN_WORDS <= _count_words(generated) <= BROADCAST_MAX_WORDS):
            generated = _normalize_sms_text(
                _rewrite_sms_to_broadcast_window(client=client, message=generated)
            )
        generated = _coerce_to_word_window(
            generated,
            min_words=BROADCAST_MIN_WORDS,
            max_words=BROADCAST_MAX_WORDS,
        )
        return generated
    except Exception as exc:
        if _is_quota_error(exc):
            return _build_broadcast_fallback_message(clean_brief)
        _raise_openai_unavailable(exc)
        raise  # unreachable; keeps type-checkers satisfied


def _get_broadcast_demo_recipients() -> list[str]:
    raw = (
        config.get("MARKETING_BROADCAST_TEST_PHONES")
        or os.getenv("MARKETING_BROADCAST_TEST_PHONES")
        or "7352075812"
    )
    candidates = [token.strip() for token in raw.split(",") if token.strip()]

    recipients: list[str] = []
    for token in candidates:
        try:
            normalized = _normalize_destination_phone(token)
        except HTTPException:
            continue
        if normalized not in recipients:
            recipients.append(normalized)

    if not recipients:
        raise HTTPException(
            status_code=500,
            detail="No valid MARKETING_BROADCAST_TEST_PHONES configured for demo broadcast.",
        )

    return recipients


def _build_manager_campaign_preview(
    *,
    payload: ManagerMarketingPreviewRequest,
    session: Session,
    auth_payload: dict,
) -> ManagerMarketingPreviewResponse:
    manager = _get_manager_user(auth_payload, session)
    restaurant_id = manager.restaurant_id
    normalized_phone = _normalize_destination_phone(payload.phone)
    phone_candidates = _phone_lookup_candidates(payload.phone)

    restaurant = session.get(Restaurants, restaurant_id)
    restaurant_name = restaurant.name if restaurant else "your restaurant"

    rows = session.execute(
        sa.text(
            """
            SELECT m.name AS dish_name, o.quantity
            FROM orders o
            JOIN menu m ON m.id = o.menu_id
            WHERE o.customer_ph_no = ANY(:phones)
              AND o.restaurant_id = :restaurant_id
            ORDER BY o.created_at DESC
            LIMIT 100
            """
        ),
        {"phones": phone_candidates, "restaurant_id": str(restaurant_id)},
    ).all()

    if not rows:
        return ManagerMarketingPreviewResponse(
            phone=normalized_phone,
            restaurant_id=str(restaurant_id),
            restaurant_name=restaurant_name,
            order_count=0,
            top_dishes=[],
            generated_message=_normalize_sms_text(
                f"Hi! We miss serving you at {restaurant_name}. Try our chef specials today and get a complimentary dessert on orders above Rs 799."
            ),
            max_chars=PROMO_MAX_CHARS,
        )

    dish_counter: Counter[str] = Counter()
    order_count = len(rows)
    for row in rows:
        dish_counter[row.dish_name] += int(row.quantity)

    top_dishes = [name for name, _ in dish_counter.most_common(3)]
    prompt = (
        f"Generate one short promotional SMS (max {PROMO_MAX_WORDS} words, max {PROMO_MAX_CHARS} chars) for a restaurant customer. "
        f"Restaurant: {restaurant_name}. "
        f"Recent favorite dishes: {', '.join(top_dishes)}. "
        "Tone: friendly, direct, plain ASCII only, no emojis, include a clear call to action."
    )

    client = _get_openai_client()
    try:
        completion = client.chat.completions.create(
            model=PROMO_MODEL,
            messages=[
                {"role": "system", "content": "You write concise restaurant marketing SMS copy."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.6,
            max_completion_tokens=PROMO_MAX_TOKENS,
        )
        generated_raw = completion.choices[0].message.content or ""
        generated = _normalize_sms_text(
            _rewrite_sms_to_word_limit(client=client, message=generated_raw)
        )
    except Exception as exc:
        if _is_quota_error(exc):
            generated = _normalize_sms_text(_build_fallback_sms(top_dishes))
        else:
            _raise_openai_unavailable(exc)

    return ManagerMarketingPreviewResponse(
        phone=normalized_phone,
        restaurant_id=str(restaurant_id),
        restaurant_name=restaurant_name,
        order_count=order_count,
        top_dishes=top_dishes,
        generated_message=generated,
        max_chars=PROMO_MAX_CHARS,
    )


@router.post("/marketing/preview", response_model=ManagerMarketingPreviewResponse)
def manager_marketing_preview(
    payload: ManagerMarketingPreviewRequest,
    session: Session = Depends(get_session),
    auth_payload: dict = Depends(require_manager_only),
):
    return _build_manager_campaign_preview(payload=payload, session=session, auth_payload=auth_payload)


@router.post("/marketing/send", response_model=ManagerMarketingSendResponse)
def manager_marketing_send(
    payload: ManagerMarketingSendRequest,
    session: Session = Depends(get_session),
    auth_payload: dict = Depends(require_manager_only),
):
    preview = _build_manager_campaign_preview(
        payload=ManagerMarketingPreviewRequest(phone=payload.phone),
        session=session,
        auth_payload=auth_payload,
    )
    _send_sms_via_twilio(to_phone=preview.phone, message=preview.generated_message)

    return ManagerMarketingSendResponse(
        phone=preview.phone,
        restaurant_id=preview.restaurant_id,
        sent=True,
        provider="twilio",
        generated_message=preview.generated_message,
    )


def _build_manager_broadcast_preview(
    *,
    payload: ManagerBroadcastPreviewRequest,
    session: Session,
    auth_payload: dict,
) -> ManagerBroadcastPreviewResponse:
    # Auth and restaurant assignment check (manager-only feature).
    _get_manager_user(auth_payload, session)

    recipients = _get_broadcast_demo_recipients()
    generated_message = _generate_broadcast_message_from_brief(payload.brief)

    return ManagerBroadcastPreviewResponse(
        brief=payload.brief,
        generated_message=generated_message,
        recipients=recipients,
        recipient_count=len(recipients),
        min_words=BROADCAST_MIN_WORDS,
        max_words=BROADCAST_MAX_WORDS,
    )


@router.post("/marketing/broadcast/preview", response_model=ManagerBroadcastPreviewResponse)
def manager_broadcast_preview(
    payload: ManagerBroadcastPreviewRequest,
    session: Session = Depends(get_session),
    auth_payload: dict = Depends(require_manager_only),
):
    return _build_manager_broadcast_preview(payload=payload, session=session, auth_payload=auth_payload)


@router.post("/marketing/broadcast/send", response_model=ManagerBroadcastSendResponse)
def manager_broadcast_send(
    payload: ManagerBroadcastSendRequest,
    session: Session = Depends(get_session),
    auth_payload: dict = Depends(require_manager_only),
):
    preview = _build_manager_broadcast_preview(
        payload=ManagerBroadcastPreviewRequest(brief=payload.brief),
        session=session,
        auth_payload=auth_payload,
    )

    for phone in preview.recipients:
        _send_sms_via_twilio(to_phone=phone, message=preview.generated_message)

    return ManagerBroadcastSendResponse(
        sent=True,
        provider="twilio",
        sent_count=len(preview.recipients),
        recipients=preview.recipients,
        generated_message=preview.generated_message,
    )