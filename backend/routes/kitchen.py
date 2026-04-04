from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from pydantic import BaseModel
from sqlmodel import Session, select

from database import get_session
from models import Menu, Orders
from security import decode_access_token

router = APIRouter()


def require_kitchen(request: Request) -> dict:
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    payload = decode_access_token(token)
    if not payload or payload.get("role") not in ("kitchen_staff", "admin", "manager"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Kitchen access required")
    return payload


def _resolve_restaurant_scope(payload: dict, requested_restaurant_id: UUID | None) -> UUID | None:
    token_restaurant_id = payload.get("restaurant_id")
    if token_restaurant_id:
        token_restaurant_uuid = UUID(token_restaurant_id)
        if requested_restaurant_id and requested_restaurant_id != token_restaurant_uuid:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Restaurant scope mismatch")
        return token_restaurant_uuid
    return requested_restaurant_id


@router.get("/kitchen")
def get_kitchen_display(
    payload: dict = Depends(require_kitchen),
):
    """Kitchen staff dashboard - only accessible by kitchen staff"""
    return {
        "message": "Welcome to Kitchen Display",
        "user_id": payload.get("sub"),
        "role": payload.get("role"),
    }


@router.get("/kitchen/orders")
def get_kitchen_orders(
    restaurant_id: UUID | None = None,
    status_filter: str | None = Query(default=None, alias="status"),
    limit: int = Query(default=50, ge=1, le=200),
    session: Session = Depends(get_session),
    payload: dict = Depends(require_kitchen),
):
    """Read kitchen orders with optional filters."""
    restaurant_id = _resolve_restaurant_scope(payload, restaurant_id)
    statement = select(Orders, Menu.price).join(Menu, Menu.id == Orders.menu_id)
    if restaurant_id:
        statement = statement.where(Orders.restaurant_id == restaurant_id)
    if status_filter:
        statement = statement.where(Orders.status == status_filter)

    orders = session.exec(statement.limit(limit)).all()

    return {
        "orders": [
            {
                "id": str(row.Orders.id),
                "restaurant_id": str(row.Orders.restaurant_id),
                "table_no": row.Orders.table_no,
                "status": row.Orders.status,
                "total_amount": float(row.Orders.quantity * row.price),
                "created_at": row.Orders.created_at.isoformat() if row.Orders.created_at else None,
                "served_at": None,
            }
            for row in orders
        ],
        "count": len(orders),
    }


@router.post("/kitchen/orders/{order_id}/complete")
def complete_order(
    order_id: UUID,
    session: Session = Depends(get_session),
    _: dict = Depends(require_kitchen),
):
    """Mark an order as served by kitchen."""
    order = session.get(Orders, order_id)
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")

    if order.status == "served":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Order is already served",
        )

    order.status = "served"
    session.add(order)
    session.commit()

    return {
        "status": "Order marked as served",
        "order_id": str(order.id),
    }


class InventoryUpdateRequest(BaseModel):
    menu_id: UUID
    is_available: bool
    restaurant_id: UUID | None = None


@router.post("/kitchen/inventory/update")
def update_inventory(
    payload: InventoryUpdateRequest,
    session: Session = Depends(get_session),
    request_payload: dict = Depends(require_kitchen),
):
    """Update inventory availability for a menu item."""
    menu_item = session.get(Menu, payload.menu_id)
    if not menu_item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Menu item not found")

    scoped_restaurant_id = _resolve_restaurant_scope(request_payload, payload.restaurant_id)
    if scoped_restaurant_id and menu_item.restaurant_id != scoped_restaurant_id:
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
