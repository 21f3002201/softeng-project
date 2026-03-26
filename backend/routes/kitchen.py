from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from database import get_session
from models import Users
from security import RoleChecker, get_current_user

router = APIRouter()

kitchen_only = RoleChecker(["kitchen_staff"])


@router.get("/kitchen")
def get_kitchen_display(
    session: Session = Depends(get_session),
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
    session: Session = Depends(get_session),
    current_user: Users = Depends(get_current_user),
    _: Users = Depends(kitchen_only),
):
    """Get pending orders for kitchen"""
    # Placeholder - will be connected to actual orders table
    return {
        "orders": [],
        "message": "No pending orders",
    }


@router.post("/kitchen/orders/{order_id}/complete")
def complete_order(
    order_id: str,
    session: Session = Depends(get_session),
    current_user: Users = Depends(get_current_user),
    _: Users = Depends(kitchen_only),
):
    """Mark an order as completed"""
    # Placeholder - will be connected to actual orders table
    return {
        "status": "Order marked as completed",
        "order_id": order_id,
    }
