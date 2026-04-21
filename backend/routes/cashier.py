import uuid
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel
from sqlmodel import Session, select

from database import get_session
from models import Orders, Menu, Tables, Feedback, Bills
from security import decode_access_token

router = APIRouter(prefix="/cashier", tags=["cashier"])

TAX_RATE = 0.10


def require_cashier(request: Request) -> dict:
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    payload = decode_access_token(token)
    if not payload or payload.get("role") not in ("admin", "manager", "cashier"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cashier access required")
    return payload


class ProcessPayment(BaseModel):
    table_no: int
    restaurant_id: uuid.UUID
    payment_method: str  # "cash" | "card" | "upi"


@router.get("/tables/{restaurant_id}")
def get_tables_with_status(
    restaurant_id: uuid.UUID,
    session: Session = Depends(get_session),
    _: dict = Depends(require_cashier),
):
    """
    Reads directly from the tables table — status is always accurate
    because waiter.py updates it on every order placed / completed.
    """
    rows = session.exec(
        select(Tables)
        .where(Tables.restaurant_id == restaurant_id)
        .order_by(Tables.table_no)
    ).all()

    def _map(s: str) -> str:
        if s == "occupied":       return "OCCUPIED"
        if s == "bill_requested": return "BILL_REQUESTED"
        return "EMPTY"

    return [
        {
            "id":       f"T{r.table_no}",
            "table_no": r.table_no,
            "seats":    4,
            "status":   _map(r.status),
        }
        for r in rows
    ]


@router.get("/bill/{restaurant_id}/{table_no}")
def get_bill(
    restaurant_id: uuid.UUID,
    table_no: int,
    session: Session = Depends(get_session),
    _: dict = Depends(require_cashier),
):
    rows = session.exec(
        select(Orders, Menu.name, Menu.price)
        .join(Menu, Menu.id == Orders.menu_id)
        .where(
            Orders.restaurant_id == restaurant_id,
            Orders.table_no == table_no,
            # Include pending/preparing/ready/completed(served) — exclude cancelled and done(paid)
            Orders.status.notin_(["cancelled", "done"]),
        )
    ).all()

    if not rows:
        raise HTTPException(status_code=404, detail="No active orders for this table")

    items = []
    subtotal = 0.0
    order_group_id = None

    for row in rows:
        amount = row.price * row.Orders.quantity
        subtotal += amount
        if not order_group_id and row.Orders.order_group_id:
            order_group_id = str(row.Orders.order_group_id)
        items.append({
            "order_id":   str(row.Orders.id),
            "name":       row.name,
            "quantity":   row.Orders.quantity,
            "unit_price": row.price,
            "amount":     amount,
        })

    tax   = round(subtotal * TAX_RATE, 2)
    total = round(subtotal + tax, 2)

    return {
        "table_no":       table_no,
        "order_group_id": order_group_id,
        "items":          items,
        "subtotal":       round(subtotal, 2),
        "tax_rate":       TAX_RATE,
        "tax":            tax,
        "total":          total,
    }


@router.post("/payment")
def process_payment(
    payload: ProcessPayment,
    session: Session = Depends(get_session),
    _: dict = Depends(require_cashier),
):
    orders = session.exec(
        select(Orders).where(
            Orders.restaurant_id == payload.restaurant_id,
            Orders.table_no == payload.table_no,
            Orders.status.notin_(["cancelled", "done"]),  # exclude already paid
        )
    ).all()

    if not orders:
        raise HTTPException(status_code=404, detail="No active orders found for this table")

    # Mark all orders as "done" — final paid state
    for order in orders:
        order.status = "done"
        session.add(order)

    # Free the table — back to available
    table = session.exec(
        select(Tables).where(
            Tables.restaurant_id == payload.restaurant_id,
            Tables.table_no == payload.table_no,
        )
    ).first()
    if table:
        table.status = "available"
        session.add(table)

    # ── Create a bill record for each order ───────────────────────────────────
    # Fetch menu prices for amount calculation
    from sqlalchemy import func as sqlfunc
    subtotal = 0.0
    for order in orders:
        menu_item = session.get(Menu, order.menu_id)
        if menu_item:
            subtotal += menu_item.price * order.quantity

    tax_amount      = round(subtotal * TAX_RATE, 2)
    total_amount    = round(subtotal, 2)
    final_amount    = round(subtotal + tax_amount, 2)

    # One bill per order (bills.order_id → orders.id is a 1:1 FK)
    for order in orders:
        menu_item  = session.get(Menu, order.menu_id)
        item_price = (menu_item.price if menu_item else 0) * order.quantity
        item_tax   = round(item_price * TAX_RATE, 2)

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
        "message":        "Payment processed successfully",
        "table_no":       payload.table_no,
        "payment_method": payload.payment_method,
        "orders_closed":  len(orders),
        "total_billed":   final_amount,
    }


# ─── Feedback ─────────────────────────────────────────────────────────────────

class SubmitFeedback(BaseModel):
    restaurant_id: uuid.UUID
    table_no: int
    order_group_id: Optional[uuid.UUID] = None
    rating: Optional[int] = None       # 1–5 stars
    comment: Optional[str] = None


@router.post("/feedback", status_code=status.HTTP_201_CREATED)
def submit_feedback(
    payload: SubmitFeedback,
    session: Session = Depends(get_session),
    # No auth required — customer submits this
):
    fb = Feedback(
        restaurant_id=payload.restaurant_id,
        table_no=payload.table_no,
        order_group_id=payload.order_group_id,
        rating=payload.rating,
        comment=payload.comment,
    )
    session.add(fb)
    session.commit()
    session.refresh(fb)
    return {"message": "Feedback submitted. Thank you!", "id": str(fb.id)}