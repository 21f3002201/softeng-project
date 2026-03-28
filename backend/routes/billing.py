from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel import Session, select

from database import get_session
from models import Orders, Users
from security import RoleChecker, get_current_user

router = APIRouter()

biller_only = RoleChecker(["biller"])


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
    order.paid_at = datetime.utcnow()
    session.add(order)
    session.commit()

    return {
        "order_id": str(order.id),
        "status": order.status,
        "message": "Payment completed",
    }


@router.get("/billing")
def get_billing_display(
    current_user: Users = Depends(get_current_user),
    _: Users = Depends(biller_only),
):
    """Billing staff dashboard - only accessible by billing staff"""
    return {
        "message": "Welcome to Billing System",
        "user_id": str(current_user.id),
        "email": current_user.email,
        "name": current_user.name,
    }


@router.get("/billing/invoices")
def get_invoices(
    restaurant_id: UUID | None = None,
    status_filter: str | None = Query(default=None, alias="status"),
    session: Session = Depends(get_session),
    _current_user: Users = Depends(get_current_user),
    _: Users = Depends(biller_only),
):
    """Get invoices derived from order/payment status."""
    statement = select(Orders)
    if restaurant_id:
        statement = statement.where(Orders.restaurant_id == restaurant_id)

    if status_filter:
        statement = statement.where(Orders.status == status_filter)
    else:
        statement = statement.where(
            Orders.status.in_(["ready_for_payment", "paid", "served"])
        )

    orders = session.exec(statement).all()

    return {
        "invoices": [
            {
                "invoice_id": str(order.id),
                "order_id": str(order.id),
                "restaurant_id": str(order.restaurant_id),
                "table_no": order.table_no,
                "amount": float(order.total_amount),
                "status": order.status,
                "payment_requested_at": (
                    order.payment_requested_at.isoformat()
                    if order.payment_requested_at
                    else None
                ),
                "paid_at": order.paid_at.isoformat() if order.paid_at else None,
            }
            for order in orders
        ],
        "count": len(orders),
    }


@router.post("/billing/notify-payment/{order_id}")
def notify_payment(
    order_id: UUID,
    session: Session = Depends(get_session),
    _current_user: Users = Depends(get_current_user),
    _: Users = Depends(biller_only),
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
    order.payment_requested_at = datetime.utcnow()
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
    _current_user: Users = Depends(get_current_user),
    _: Users = Depends(biller_only),
):
    """Complete payment for an order."""
    return _complete_payment_for_order(order_id, session)


@router.post("/billing/invoices/{invoice_id}/process")
def process_invoice(
    invoice_id: UUID,
    session: Session = Depends(get_session),
    _current_user: Users = Depends(get_current_user),
    _: Users = Depends(biller_only),
):
    """Backward-compatible alias: process invoice as payment completion."""
    return _complete_payment_for_order(invoice_id, session)


@router.get("/billing/accountsreceivable")
def get_accounts_receivable(
    session: Session = Depends(get_session),
    _current_user: Users = Depends(get_current_user),
    _: Users = Depends(biller_only),
):
    """Get accounts receivable summary from unpaid orders."""
    receivable_orders = session.exec(
        select(Orders).where(Orders.status.in_(["served", "ready_for_payment"]))
    ).all()

    total_receivable = sum(float(order.total_amount) for order in receivable_orders)

    return {
        "total_receivable": round(total_receivable, 2),
        "pending_payments": len(receivable_orders),
    }
