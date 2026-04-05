from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select
from typing import List, Optional
from uuid import UUID
from pydantic import BaseModel
from uuid import uuid4
from datetime import datetime, timezone

from models import Orders, PaymentMethod, Users, Roles
from database import get_session

router = APIRouter()


@router.patch("/orders/{order_group_id}/notify-payment", status_code=200)
def notify_cashier_for_payment(
    order_group_id: UUID,
    staff_id: UUID = Query(..., description="Kitchen staff user ID who served the order"),
    session: Session = Depends(get_session),
):
    """
    Notify cashier that order is served and ready for payment.
    Only kitchen staff can trigger this after marking order as done.
    """
    # Validate staff exists and is kitchen staff
    staff_statement = select(Users).join(Roles).where(
        Users.id == staff_id,
        Users.is_deleted == False,
        Users.blocked == False,
        Users.status == "active",
        Roles.name == "kitchen_staff"
    )
    staff = session.exec(staff_statement).first()

    if not staff:
        raise HTTPException(
            status_code=403,
            detail="Unauthorized: Only active kitchen staff can notify for payment"
        )

    # Fetch all orders in the group
    statement = select(Orders).where(
        Orders.order_group_id == order_group_id,
        Orders.restaurant_id == staff.restaurant_id,
    )
    orders = session.exec(statement).all()

    if not orders:
        raise HTTPException(
            status_code=404,
            detail="Order not found for given order_group_id"
        )

    # Check if order is done (served)
    if not all(o.status == "done" for o in orders):
        raise HTTPException(
            status_code=400,
            detail="Order must be marked as done before notifying for payment"
        )

    # Check if already paid
    if any(o.status == "paid" for o in orders):
        raise HTTPException(
            status_code=400,
            detail="Order is already paid"
        )

    # Update status to 'ready_for_payment' or similar
    for order in orders:
        order.status = "ready_for_payment"
        session.add(order)

    session.commit()

    # In a real app, you'd send notification to cashier here
    # e.g., WebSocket, SMS, email, or push notification

    return {
        "message": "Cashier notified for payment",
        "order_group_id": str(order_group_id),
        "table_no": orders[0].table_no,
        "total_items": len(orders)
    }


@router.post("/orders/{order_group_id}/complete-payment", status_code=200)
def complete_payment(
    order_group_id: UUID,
    cashier_id: UUID = Query(..., description="Cashier user ID"),
    payment_method: PaymentMethod = Query(..., description="Payment method: cash, card, upi"),
    discount_amount: Optional[Decimal] = Query(None, description="Discount amount if any"),
    session: Session = Depends(get_session),
):
    # ... rest of the code stays the same
    """
    Mark order as paid. Only cashier can do this.
    """
    # Validate cashier exists and has cashier role
    cashier_statement = select(Users).join(Roles).where(
        Users.id == cashier_id,
        Users.is_deleted == False,
        Users.blocked == False,
        Users.status == "active",
        Roles.name == "cashier"
    )
    cashier = session.exec(cashier_statement).first()

    if not cashier:
        raise HTTPException(
            status_code=403,
            detail="Unauthorized: Only active cashier can complete payment"
        )

    # Fetch all orders in the group
    statement = select(Orders).where(
        Orders.order_group_id == order_group_id,
        Orders.restaurant_id == cashier.restaurant_id,
    )
    orders = session.exec(statement).all()

    if not orders:
        raise HTTPException(
            status_code=404,
            detail="Order not found for given order_group_id"
        )

    # Check if order is ready for payment
    if not all(o.status in ["done", "ready_for_payment"] for o in orders):
        raise HTTPException(
            status_code=400,
            detail="Order must be served before payment can be completed"
        )

    # Check if already paid
    if any(o.status == "paid" for o in orders):
        raise HTTPException(
            status_code=400,
            detail="Order is already paid"
        )

    # Calculate total amount
    from models import Menu
    total_amount = 0
    for order in orders:
        menu_item = session.get(Menu, order.menu_id)
        if menu_item:
            total_amount += menu_item.price * order.quantity

    # Create bill record (assuming you have a Bills model)
    from models import Bills
    bill = Bills(
        id=uuid4(),
        order_group_id=order_group_id,
        restaurant_id=cashier.restaurant_id,
        total_amount=total_amount,
        payment_method=payment_method,
        cashier_id=cashier_id,
        created_at=datetime.now(timezone.utc),
        customer_ph_no=orders[0].customer_ph_no,
        table_no=orders[0].table_no,
    )
    session.add(bill)

    # Mark all orders as paid
    for order in orders:
        order.status = "paid"
        session.add(order)

    session.commit()
    session.refresh(bill)

    return {
        "message": "Payment completed successfully",
        "order_group_id": str(order_group_id),
        "bill_id": str(bill.id),
        "total_amount": total_amount,
        "payment_method": payment_method
    }