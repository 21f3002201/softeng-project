from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select
from typing import List, Optional
from uuid import UUID
from pydantic import BaseModel
from uuid import uuid4
from datetime import datetime, timezone

from models import Menu, Orders
from database import get_session

router = APIRouter()

@router.patch("/orders/{order_group_id}/cancel", status_code=200)
def cancel_order(
    order_group_id: UUID,
    customer_ph: str = Query(..., description="Customer phone number"),
    session: Session = Depends(get_session),
):
    """
    Cancel all items of an order group if status is not 'done'.
    """
    # Fetch all items of this order group belonging to this customer
    statement = select(Orders).where(
        Orders.order_group_id == order_group_id,
        Orders.customer_ph_no == customer_ph,
    )
    orders = session.exec(statement).all()

    if not orders:
        raise HTTPException(
            status_code=404,
            detail="Order not found for given order_group_id and customer_ph"
        )

    # Check if any item is already done
    done_items = [o for o in orders if o.status == "done"]
    if done_items:
        raise HTTPException(
            status_code=400,
            detail="Order cannot be cancelled as it is already completed"
        )

    # Check if already cancelled
    if all(o.status == "cancelled" for o in orders):
        raise HTTPException(
            status_code=400,
            detail="Order is already cancelled"
        )

    # Cancel all items
    for order in orders:
        order.status = "cancelled"
        session.add(order)

    session.commit()

    return {
        "message": "Order cancelled successfully",
        "order_group_id": str(order_group_id),
        "cancelled_items": len(orders)
    }