from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlmodel import Session, select

from database import get_session
from models import Menu, Orders
from security import decode_access_token

router = APIRouter()


def require_biller(request: Request) -> dict:
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    payload = decode_access_token(token)
    if not payload or payload.get("role") not in ("biller", "admin", "manager"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Billing access required")
    return payload


def _resolve_restaurant_scope(payload: dict, requested_restaurant_id: UUID | None) -> UUID | None:
    token_restaurant_id = payload.get("restaurant_id")
    if token_restaurant_id:
        token_restaurant_uuid = UUID(token_restaurant_id)
        if requested_restaurant_id and requested_restaurant_id != token_restaurant_uuid:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Restaurant scope mismatch")
        return token_restaurant_uuid
    return requested_restaurant_id


def _complete_payment_for_order(order_id: UUID, session: Session) -> dict:
    order = session.get(Orders, order_id)
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")

    if order.status not in {"ready_for_payment", "served"}:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Order is not ready for payment",
        )

    order.status = "paid"
    session.add(order)
    session.commit()

    return {
        "order_id": str(order.id),
        "status": order.status,
        "message": "Payment completed",
    }


@router.get("/billing")
def get_billing_display(
    payload: dict = Depends(require_biller),
):
    """Billing staff dashboard - only accessible by billing staff"""
    return {
        "message": "Welcome to Billing System",
        "user_id": payload.get("sub"),
        "role": payload.get("role"),
    }


@router.get("/billing/invoices")
def get_invoices(
    restaurant_id: UUID | None = None,
    status_filter: str | None = Query(default=None, alias="status"),
    session: Session = Depends(get_session),
    payload: dict = Depends(require_biller),
):
    """Get invoices derived from order/payment status."""
    restaurant_id = _resolve_restaurant_scope(payload, restaurant_id)
    statement = select(Orders, Menu.price).join(Menu, Menu.id == Orders.menu_id)
    if restaurant_id:
        statement = statement.where(Orders.restaurant_id == restaurant_id)

    if status_filter:
        statement = statement.where(Orders.status == status_filter)
    else:
        statement = statement.where(
            Orders.status.in_(["ready_for_payment", "paid", "served"])
        )

    rows = session.exec(statement).all()

    return {
        "invoices": [
            {
                "invoice_id": str(row.Orders.id),
                "order_id": str(row.Orders.id),
                "restaurant_id": str(row.Orders.restaurant_id),
                "table_no": row.Orders.table_no,
                "amount": float(row.Orders.quantity * row.price),
                "status": row.Orders.status,
                "payment_requested_at": None,
                "paid_at": None,
            }
            for row in rows
        ],
        "count": len(rows),
    }


@router.post("/billing/notify-payment/{order_id}")
def notify_payment(
    order_id: UUID,
    session: Session = Depends(get_session),
    _: dict = Depends(require_biller),
):
    """Mark served order as ready for cashier payment."""
    order = session.get(Orders, order_id)
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")

    if order.status not in {"served", "ready_for_payment"}:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only served orders can be notified for payment",
        )

    order.status = "ready_for_payment"
    session.add(order)
    session.commit()

    return {
        "order_id": str(order.id),
        "status": order.status,
        "message": "Payment notification sent",
    }


@router.post("/billing/payments/{order_id}/complete")
def complete_payment(
    order_id: UUID,
    session: Session = Depends(get_session),
    _: dict = Depends(require_biller),
):
    """Complete payment for an order."""
    return _complete_payment_for_order(order_id, session)


@router.post("/billing/invoices/{invoice_id}/process")
def process_invoice(
    invoice_id: UUID,
    session: Session = Depends(get_session),
    _: dict = Depends(require_biller),
):
    """Backward-compatible alias: process invoice as payment completion."""
    return _complete_payment_for_order(invoice_id, session)


@router.get("/billing/accountsreceivable")
def get_accounts_receivable(
    restaurant_id: UUID | None = None,
    session: Session = Depends(get_session),
    payload: dict = Depends(require_biller),
):
    """Get accounts receivable summary from unpaid orders."""
    restaurant_id = _resolve_restaurant_scope(payload, restaurant_id)
    statement = select(Orders, Menu.price).join(Menu, Menu.id == Orders.menu_id).where(
        Orders.status.in_(["served", "ready_for_payment"])
    )
    if restaurant_id:
        statement = statement.where(Orders.restaurant_id == restaurant_id)

    receivable_rows = session.exec(statement).all()

    total_receivable = sum(float(row.Orders.quantity * row.price) for row in receivable_rows)

    return {
        "total_receivable": round(total_receivable, 2),
        "pending_payments": len(receivable_rows),
    }
