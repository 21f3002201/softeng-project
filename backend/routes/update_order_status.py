from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select
from typing import List, Optional
from uuid import UUID
from pydantic import BaseModel
from uuid import uuid4
from datetime import datetime, timezone

from models import Orders, Users, Roles
from database import get_session

router = APIRouter()

@router.patch("/orders/{order_group_id}/done", status_code=200)
def mark_order_done(
    order_group_id: UUID,
    staff_id: UUID = Query(..., description="Kitchen staff user ID"),
    session: Session = Depends(get_session),
):
    """
    Mark all items of an order group as done. Only kitchen staff can do this.
    """
    # Validate staff exists, is active, not deleted, and belongs to kitchen role
    staff_statement = select(Users).join(Roles).where(
        Users.id == staff_id,
        Users.is_deleted == False,
        Users.blocked == False,
        Users.status == "active",
        Roles.name == "kitchen_staff"        # ✅ only kitchen role can mark as done
    )
    staff = session.exec(staff_statement).first()

    if not staff:
        raise HTTPException(
            status_code=403,
            detail="Unauthorized: Only active kitchen staff can update order status"
        )

    # Fetch all items of this order group belonging to staff's restaurant
    statement = select(Orders).where(
        Orders.order_group_id == order_group_id,
        Orders.restaurant_id == staff.restaurant_id,  # ✅ staff can only update their restaurant's orders
    )
    orders = session.exec(statement).all()

    if not orders:
        raise HTTPException(
            status_code=404,
            detail="Order not found for given order_group_id"
        )

    # Check if already done
    if all(o.status == "done" for o in orders):
        raise HTTPException(
            status_code=400,
            detail="Order is already marked as done"
        )

    # Check if cancelled
    if any(o.status == "cancelled" for o in orders):
        raise HTTPException(
            status_code=400,
            detail="Cannot mark a cancelled order as done"
        )

    # Mark all items as done
    for order in orders:
        order.status = "done"
        session.add(order)

    session.commit()

    return {
        "message": "Order marked as done successfully",
        "order_group_id": str(order_group_id),
        "updated_items": len(orders),
        "updated_by": str(staff_id)
    }