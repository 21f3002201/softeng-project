import uuid
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, field_validator
from sqlmodel import Session, select

from database import get_session
from models import Menu, Orders, Bills
from routes.ai import try_delete_menu_embedding, try_upsert_menu_embedding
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