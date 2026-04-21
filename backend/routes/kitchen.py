import uuid
from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel
from sqlmodel import Session, select

from database import get_session
from models import Orders, Menu
from security import decode_access_token

router = APIRouter(prefix="/kitchen", tags=["kitchen"])


def require_kitchen(request: Request) -> dict:
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    payload = decode_access_token(token)
    if not payload or payload.get("role") not in ("admin", "manager", "kitchen_staff"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Kitchen access required")
    return payload


class UpdateStatus(BaseModel):
    status: str


@router.get("/orders/{restaurant_id}")
def get_kitchen_orders(
    restaurant_id: uuid.UUID,
    session: Session = Depends(get_session),
    _: dict = Depends(require_kitchen),
):
    """
    Returns all active orders grouped by order_group_id for the kitchen display.
    Excludes completed and cancelled orders.
    """
    rows = session.exec(
        select(Orders, Menu.name, Menu.price)
        .join(Menu, Menu.id == Orders.menu_id)
        .where(
            Orders.restaurant_id == restaurant_id,
            Orders.status.notin_(["completed", "cancelled"]),
        )
        .order_by(Orders.created_at.asc())
    ).all()

    # Group by order_group_id
    groups: dict = {}
    for row in rows:
        order = row.Orders
        gid = str(order.order_group_id) if order.order_group_id else str(order.id)
        if gid not in groups:
            groups[gid] = {
                "order_group_id": gid,
                "table_no":       order.table_no,
                "created_at":     str(order.created_at),
                "status":         order.status,
                "items":          [],
            }
        groups[gid]["items"].append({
            "order_id": str(order.id),
            "name":     row.name,
            "price":    row.price,
            "quantity": order.quantity,
            "status":   order.status,
        })
        # Group status = worst status (pending > preparing > ready)
        status_priority = {"pending": 0, "preparing": 1, "ready": 2}
        current = groups[gid]["status"]
        if status_priority.get(order.status, 99) < status_priority.get(current, 99):
            groups[gid]["status"] = order.status

    return list(groups.values())


@router.patch("/orders/{order_id}/status")
def update_order_status(
    order_id: uuid.UUID,
    payload: UpdateStatus,
    session: Session = Depends(get_session),
    _: dict = Depends(require_kitchen),
):
    order = session.get(Orders, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    valid = {"pending", "preparing", "ready", "completed", "cancelled"}
    if payload.status not in valid:
        raise HTTPException(status_code=400, detail=f"Invalid status: {payload.status}")

    order.status = payload.status
    session.add(order)
    session.commit()
    session.refresh(order)
    return {"id": str(order.id), "status": order.status}


@router.patch("/orders/group/{order_group_id}/status")
def update_group_status(
    order_group_id: uuid.UUID,
    payload: UpdateStatus,
    session: Session = Depends(get_session),
    _: dict = Depends(require_kitchen),
):
    """Update all orders in a group at once (e.g. mark entire table as 'ready')."""
    orders = session.exec(
        select(Orders).where(Orders.order_group_id == order_group_id)
    ).all()
    if not orders:
        raise HTTPException(status_code=404, detail="Order group not found")

    for order in orders:
        order.status = payload.status
        session.add(order)
    session.commit()
    return {"order_group_id": str(order_group_id), "status": payload.status, "updated": len(orders)}