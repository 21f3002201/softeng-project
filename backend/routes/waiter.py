import uuid
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel
from sqlmodel import Session, select

from database import get_session
from models import Orders, Menu, Restaurants
from security import decode_access_token

router = APIRouter(prefix="/waiter", tags=["waiter"])


# ─── Auth guard ───────────────────────────────────────────────────────────────

def require_waiter(request: Request) -> dict:
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="Not authenticated")
    payload = decode_access_token(token)
    if not payload or payload.get("role") not in ("admin", "manager", "wait_staff"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Waiter access required")
    return payload


# ─── Schemas ──────────────────────────────────────────────────────────────────

class PlaceOrderItem(BaseModel):
    menu_id: uuid.UUID
    quantity: int
    table_no: int
    customer_ph_no: str


class PlaceOrderGroup(BaseModel):
    restaurant_id: uuid.UUID
    table_no: int
    customer_ph_no: str
    items: list[PlaceOrderItem]


class UpdateOrderStatus(BaseModel):
    status: str  # "pending" | "preparing" | "ready" | "completed" | "cancelled"


# ─── Tables (from restaurant JSONB) ──────────────────────────────────────────

@router.get("/tables/{restaurant_id}")
def get_tables(
    restaurant_id: uuid.UUID,
    session: Session = Depends(get_session),
    _: dict = Depends(require_waiter),
):
    """Returns the tables JSONB from the restaurant row."""
    r = session.get(Restaurants, restaurant_id)
    if not r:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    return {"tables": r.tables or []}


# ─── Menu (read-only for waiter) ──────────────────────────────────────────────

@router.get("/menu/{restaurant_id}")
def get_menu(
    restaurant_id: uuid.UUID,
    session: Session = Depends(get_session),
    _: dict = Depends(require_waiter),
):
    items = session.exec(
        select(Menu).where(
            Menu.restaurant_id == restaurant_id,
            Menu.is_available == True,   # noqa: E712
            Menu.is_deleted == False,    # noqa: E712
        ).order_by(Menu.name)
    ).all()

    return [
        {
            "id":          str(i.id),
            "name":        i.name,
            "description": i.description,
            "price":       i.price,
            "image_base64": i.image_base64,
        }
        for i in items
    ]


# ─── Orders ───────────────────────────────────────────────────────────────────

@router.get("/orders/{restaurant_id}")
def get_active_orders(
    restaurant_id: uuid.UUID,
    table_no: Optional[int] = None,
    session: Session = Depends(get_session),
    _: dict = Depends(require_waiter),
):
    """Get all non-completed orders for the restaurant, optionally filtered by table."""
    query = select(Orders, Menu.name, Menu.price).join(
        Menu, Menu.id == Orders.menu_id
    ).where(
        Orders.restaurant_id == restaurant_id,
        Orders.status.notin_(["completed", "cancelled"]),
    )
    if table_no is not None:
        query = query.where(Orders.table_no == table_no)

    rows = session.exec(query).all()

    return [
        {
            "id":              str(r.Orders.id),
            "menu_id":         str(r.Orders.menu_id),
            "menu_name":       r.name,
            "price":           r.price,
            "quantity":        r.Orders.quantity,
            "table_no":        r.Orders.table_no,
            "status":          r.Orders.status,
            "customer_ph_no":  r.Orders.customer_ph_no,
            "order_group_id":  str(r.Orders.order_group_id) if r.Orders.order_group_id else None,
            "created_at":      str(r.Orders.created_at),
        }
        for r in rows
    ]


@router.post("/orders", status_code=status.HTTP_201_CREATED)
def place_order(
    payload: PlaceOrderGroup,
    session: Session = Depends(get_session),
    _: dict = Depends(require_waiter),
):
    """Place one or more order items — all share the same order_group_id."""
    group_id = uuid.uuid4()
    created = []

    for item in payload.items:
        # Validate menu item exists and is available
        menu_item = session.get(Menu, item.menu_id)
        if not menu_item or not menu_item.is_available or menu_item.is_deleted:
            raise HTTPException(
                status_code=400,
                detail=f"Menu item {item.menu_id} is not available"
            )

        order = Orders(
            menu_id=item.menu_id,
            quantity=item.quantity,
            table_no=payload.table_no,
            customer_ph_no=payload.customer_ph_no,
            restaurant_id=payload.restaurant_id,
            status="pending",
            order_group_id=group_id,
        )
        session.add(order)
        created.append(order)

    session.commit()
    for o in created:
        session.refresh(o)

    return {
        "order_group_id": str(group_id),
        "orders_placed":  len(created),
        "table_no":       payload.table_no,
        "status":         "pending",
    }


@router.patch("/orders/{order_id}/status")
def update_order_status(
    order_id: uuid.UUID,
    payload: UpdateOrderStatus,
    session: Session = Depends(get_session),
    _: dict = Depends(require_waiter),
):
    order = session.get(Orders, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    valid_statuses = {"pending", "preparing", "ready", "completed", "cancelled"}
    if payload.status not in valid_statuses:
        raise HTTPException(status_code=400, detail=f"Invalid status: {payload.status}")

    order.status = payload.status
    session.add(order)
    session.commit()
    session.refresh(order)
    return {"id": str(order.id), "status": order.status}