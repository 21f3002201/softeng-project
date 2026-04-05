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


@router.get("/orders/ready", status_code=200)
def get_ready_orders(
    staff_id: UUID = Query(..., description="Wait staff user ID"),
    session: Session = Depends(get_session),
):
    """
    Get all orders marked as done by kitchen — for wait staff dashboard.
    Wait staff can only see their own restaurant's orders.
    """
    # Validate wait staff
    statement = select(Users).join(Roles, Users.role_id == Roles.id).where(
        Users.id         == staff_id,
        Users.is_deleted == False,
        Users.blocked    == False,
        Users.status     == "active",
        Roles.name       == "wait_staff"        # ✅ only wait staff
    )
    staff = session.exec(statement).first()

    if not staff:
        raise HTTPException(
            status_code=403,
            detail="Unauthorized: Only active wait staff can access this"
        )

    # Fetch all done orders for this restaurant, grouped by order_group_id
    statement = select(Orders).where(
        Orders.restaurant_id == staff.restaurant_id,  # ✅ own restaurant only
        Orders.status        == "done"                # ✅ only done orders
    ).order_by(Orders.created_at.asc())               # oldest first — serve in order

    orders = session.exec(statement).all()

    # Group by order_group_id for clean dashboard view
    grouped = {}
    for order in orders:
        key = str(order.order_group_id)
        if key not in grouped:
            grouped[key] = {
                "order_group_id": key,
                "table_no":       order.table_no,
                "customer_ph":    order.customer_ph_no,
                "created_at":     order.created_at,
                "items":          []
            }
        grouped[key]["items"].append({
            "menu_id":  str(order.menu_id),
            "quantity": order.quantity,
        })

    return {
        "restaurant_id": str(staff.restaurant_id),
        "ready_orders":  list(grouped.values()),
        "total_tables":  len(grouped)
    }