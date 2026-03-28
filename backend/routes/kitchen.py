from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel
from sqlmodel import Session, select

from database import get_session
from models import Menu, Orders, Users
from security import RoleChecker, get_current_user

router = APIRouter()

kitchen_only = RoleChecker(["kitchen_staff"])


@router.get("/kitchen")
def get_kitchen_display(
    current_user: Users = Depends(get_current_user),
    _: Users = Depends(kitchen_only),
):
    """Kitchen staff dashboard - only accessible by kitchen staff"""
    return {
        "message": "Welcome to Kitchen Display",
        "user_id": str(current_user.id),
        "email": current_user.email,
        "name": current_user.name,
    }


@router.get("/kitchen/orders")
def get_kitchen_orders(
    restaurant_id: UUID | None = None,
    status_filter: str | None = Query(default=None, alias="status"),
    limit: int = Query(default=50, ge=1, le=200),
    session: Session = Depends(get_session),
    _current_user: Users = Depends(get_current_user),
    _: Users = Depends(kitchen_only),
):
    """Read kitchen orders with optional filters."""
    statement = select(Orders)
    if restaurant_id:
        statement = statement.where(Orders.restaurant_id == restaurant_id)
    if status_filter:
        statement = statement.where(Orders.status == status_filter)

    orders = session.exec(statement.limit(limit)).all()

    return {
        "orders": [
            {
                "id": str(order.id),
                "restaurant_id": str(order.restaurant_id),
                "table_no": order.table_no,
                "status": order.status,
                "total_amount": float(order.total_amount),
                "created_at": order.created_at.isoformat() if order.created_at else None,
                "served_at": order.served_at.isoformat() if order.served_at else None,
            }
            for order in orders
        ],
        "count": len(orders),
    }


@router.post("/kitchen/orders/{order_id}/complete")
def complete_order(
    order_id: UUID,
    session: Session = Depends(get_session),
    _current_user: Users = Depends(get_current_user),
    _: Users = Depends(kitchen_only),
):
    """Mark an order as served by kitchen."""
    order = session.get(Orders, order_id)
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")

    if order.status == "paid":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Paid orders cannot be changed by kitchen",
        )

    order.status = "served"
    order.served_at = datetime.utcnow()
    session.add(order)
    session.commit()

    return {
        "status": "Order marked as served",
        "order_id": str(order.id),
    }


class InventoryUpdateRequest(BaseModel):
    menu_id: int
    is_available: bool
    restaurant_id: UUID | None = None


@router.post("/kitchen/inventory/update")
def update_inventory(
    payload: InventoryUpdateRequest,
    session: Session = Depends(get_session),
    _current_user: Users = Depends(get_current_user),
    _: Users = Depends(kitchen_only),
):
    """Update inventory availability for a menu item."""
    menu_item = session.get(Menu, payload.menu_id)
    if not menu_item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Menu item not found")

    if payload.restaurant_id and menu_item.restaurant_id != payload.restaurant_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Menu item does not belong to the provided restaurant",
        )

    menu_item.is_available = payload.is_available
    session.add(menu_item)
    session.commit()

    return {
        "menu_id": menu_item.id,
        "is_available": menu_item.is_available,
        "message": "Inventory availability updated",
    }
