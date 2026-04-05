import uuid
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlmodel import Session, select
from sqlalchemy import func

from database import get_session
from models import Orders, Menu, Restaurants, Feedback, Bills

router = APIRouter(prefix="/customer", tags=["customer"])

TAX_RATE = 0.10


# ─── Schemas ──────────────────────────────────────────────────────────────────

class PlaceOrderItem(BaseModel):
    menu_id: uuid.UUID
    quantity: int


class PlaceOrderRequest(BaseModel):
    restaurant_id: uuid.UUID
    customer_ph_no: str
    items: list[PlaceOrderItem]
    # table_no is always None for takeaway customers


class SubmitFeedback(BaseModel):
    restaurant_id: uuid.UUID
    order_group_id: uuid.UUID
    rating: Optional[int] = None
    comment: Optional[str] = None


class ProcessPayment(BaseModel):
    restaurant_id: uuid.UUID
    order_group_id: uuid.UUID
    payment_method: str  # "cash" | "card" | "upi"


# ─── Restaurant info (for QR landing page) ───────────────────────────────────

@router.get("/restaurant/{restaurant_id}")
def get_restaurant_info(
    restaurant_id: uuid.UUID,
    session: Session = Depends(get_session),
):
    r = session.get(Restaurants, restaurant_id)
    if not r:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    # Explicit boolean check — avoids SQLModel bool mapping quirks
    if r.blocked is True or r.blocked == 1:
        raise HTTPException(status_code=403, detail="Restaurant is currently unavailable")
    return {
        "id":           str(r.id),
        "name":         r.name,
        "city":         r.city,
        "address":      r.address,
        "opening_time": str(r.opening_time) if r.opening_time else None,
        "closing_time": str(r.closing_time) if r.closing_time else None,
    }


# ─── Menu (public, no auth) ───────────────────────────────────────────────────

@router.get("/menu/{restaurant_id}")
def get_menu(
    restaurant_id: uuid.UUID,
    session: Session = Depends(get_session),
):
    items = session.exec(
        select(Menu).where(
            Menu.restaurant_id == restaurant_id,
            Menu.is_available == True,   # noqa: E712
            Menu.is_deleted == False,    # noqa: E712
        ).order_by(Menu.name)
    ).all()

    return [
        {
            "id":           str(i.id),
            "name":         i.name,
            "description":  i.description,
            "price":        i.price,
            "image_base64": i.image_base64 or "",
        }
        for i in items
    ]


# ─── Place order (takeaway — table_no is NULL) ────────────────────────────────

@router.post("/orders", status_code=status.HTTP_201_CREATED)
def place_order(
    payload: PlaceOrderRequest,
    session: Session = Depends(get_session),
):
    if not payload.items:
        raise HTTPException(status_code=400, detail="Order must have at least one item")

    group_id = uuid.uuid4()
    created = []

    for item in payload.items:
        menu_item = session.get(Menu, item.menu_id)
        if not menu_item or not menu_item.is_available or menu_item.is_deleted:
            raise HTTPException(
                status_code=400,
                detail=f"Menu item '{item.menu_id}' is unavailable"
            )

        order = Orders(
            menu_id=menu_item.id,
            quantity=item.quantity,
            table_no=None,          # takeaway — no table
            customer_ph_no=payload.customer_ph_no,
            restaurant_id=payload.restaurant_id,
            status="pending",
            order_group_id=group_id,
        )
        session.add(order)
        created.append(order)

    session.commit()
    for o in created:
        session.refresh(o)

    return {
        "order_group_id": str(group_id),
        "orders_placed":  len(created),
        "status":         "pending",
        "message":        "Order placed! Please wait while the kitchen prepares your order.",
    }


# ─── Order status polling ─────────────────────────────────────────────────────

@router.get("/orders/{order_group_id}")
def get_order_status(
    order_group_id: uuid.UUID,
    session: Session = Depends(get_session),
):
    rows = session.exec(
        select(Orders, Menu.name, Menu.price)
        .join(Menu, Menu.id == Orders.menu_id)
        .where(Orders.order_group_id == order_group_id)
    ).all()

    if not rows:
        raise HTTPException(status_code=404, detail="Order not found")

    items = []
    subtotal = 0.0

    for row in rows:
        amount = row.price * row.Orders.quantity
        subtotal += amount
        items.append({
            "order_id":  str(row.Orders.id),
            "name":      row.name,
            "quantity":  row.Orders.quantity,
            "price":     row.price,
            "amount":    amount,
            "status":    row.Orders.status,
        })

    # Overall group status = worst status
    priority = {"pending": 0, "preparing": 1, "ready": 2, "completed": 3, "done": 4}
    overall = min(items, key=lambda x: priority.get(x["status"], 99))["status"]

    tax   = round(subtotal * TAX_RATE, 2)
    total = round(subtotal + tax, 2)

    return {
        "order_group_id": str(order_group_id),
        "overall_status": overall,
        "items":          items,
        "subtotal":       round(subtotal, 2),
        "tax_rate":       TAX_RATE,
        "tax":            tax,
        "total":          total,
    }


# ─── Payment ──────────────────────────────────────────────────────────────────

@router.post("/payment")
def process_payment(
    payload: ProcessPayment,
    session: Session = Depends(get_session),
):
    orders = session.exec(
        select(Orders).where(
            Orders.order_group_id == payload.order_group_id,
            Orders.status.notin_(["cancelled", "done"]),
        )
    ).all()

    if not orders:
        raise HTTPException(status_code=404, detail="No payable orders found")

    for order in orders:
        order.status = "done"
        session.add(order)

    # ── Create bill records ────────────────────────────────────────────────────
    for order in orders:
        menu_item  = session.get(Menu, order.menu_id)
        item_price = (menu_item.price if menu_item else 0) * order.quantity
        item_tax   = round(item_price * 0.10, 2)

        bill = Bills(
            total_amount    = round(item_price, 2),
            tax_amount      = item_tax,
            discount_amount = None,
            final_amount    = round(item_price + item_tax, 2),
            payment_method  = payload.payment_method,
            payment_status  = True,
            order_id        = order.id,
        )
        session.add(bill)

    session.commit()

    return {
        "message":        "Payment successful! Thank you.",
        "payment_method": payload.payment_method,
        "orders_closed":  len(orders),
    }


# ─── Feedback ─────────────────────────────────────────────────────────────────

@router.post("/feedback", status_code=status.HTTP_201_CREATED)
def submit_feedback(
    payload: SubmitFeedback,
    session: Session = Depends(get_session),
):
    fb = Feedback(
        restaurant_id=payload.restaurant_id,
        table_no=0,              # 0 = takeaway
        order_group_id=payload.order_group_id,
        rating=payload.rating,
        comment=payload.comment,
    )
    session.add(fb)
    session.commit()
    return {"message": "Thank you for your feedback!"}