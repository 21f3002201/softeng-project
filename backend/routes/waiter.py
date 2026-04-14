import uuid
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel
from sqlmodel import Session, select

from database import get_session
from models import Orders, Menu, Tables
from security import decode_access_token

router = APIRouter(prefix="/waiter", tags=["waiter"])


def require_waiter(request: Request) -> dict:
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    payload = decode_access_token(token)
    if not payload or payload.get("role") not in ("admin", "manager", "wait_staff"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Waiter access required")
    return payload


class PlaceOrderGroup(BaseModel):
    restaurant_id: uuid.UUID
    table_no: int
    customer_ph_no: str
    items: list[dict]  # [{menu_id, quantity}]


class UpdateOrderStatus(BaseModel):
    status: str


# ─── Tables — from real tables table ─────────────────────────────────────────

@router.get("/tables/{restaurant_id}")
def get_tables(
    restaurant_id: uuid.UUID,
    session: Session = Depends(get_session),
    _: dict = Depends(require_waiter),
):
    rows = session.exec(
        select(Tables)
        .where(Tables.restaurant_id == restaurant_id)
        .order_by(Tables.table_no)
    ).all()

    def _map_status(s: str) -> str:
        if s == "occupied":       return "OCCUPIED"
        if s == "bill_requested": return "BILL_REQUESTED"
        return "EMPTY"

    return [
        {
            "id":         f"T{r.table_no}",
            "table_no":   r.table_no,
            "table_uuid": str(r.id),
            "seats":      4,
            "status":     _map_status(r.status),
        }
        for r in rows
    ]


def _set_table_status(session: Session, restaurant_id: uuid.UUID, table_no: int, new_status: str):
    """Helper to update a table's status by table_no."""
    table = session.exec(
        select(Tables).where(
            Tables.restaurant_id == restaurant_id,
            Tables.table_no == table_no,
        )
    ).first()
    if table:
        table.status = new_status
        session.add(table)


# ─── Menu ─────────────────────────────────────────────────────────────────────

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
            "id":           str(i.id),
            "name":         i.name,
            "description":  i.description,
            "price":        i.price,
            "image_base64": i.image_base64 or "",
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
    query = (
        select(Orders, Menu.name, Menu.price)
        .join(Menu, Menu.id == Orders.menu_id)
        .where(
            Orders.restaurant_id == restaurant_id,
            # Show everything except paid(done) and cancelled
            # completed = served, still visible until cashier closes bill
            Orders.status.notin_(["done", "cancelled"]),
        )
    )
    if table_no is not None:
        query = query.where(Orders.table_no == table_no)

    rows = session.exec(query).all()

    return [
        {
            "id":             str(r.Orders.id),
            "menu_id":        str(r.Orders.menu_id),
            "menu_name":      r.name,
            "price":          r.price,
            "quantity":       r.Orders.quantity,
            "table_no":       r.Orders.table_no,
            "status":         r.Orders.status,
            "customer_ph_no": r.Orders.customer_ph_no,
            "order_group_id": str(r.Orders.order_group_id) if r.Orders.order_group_id else None,
            "created_at":     str(r.Orders.created_at),
        }
        for r in rows
    ]


@router.post("/orders", status_code=status.HTTP_201_CREATED)
def place_order(
    payload: PlaceOrderGroup,
    session: Session = Depends(get_session),
    _: dict = Depends(require_waiter),
):
    group_id = uuid.uuid4()
    created = []

    for item in payload.items:
        menu_item = session.get(Menu, uuid.UUID(str(item["menu_id"])))
        if not menu_item or not menu_item.is_available or menu_item.is_deleted:
            raise HTTPException(status_code=400,
                detail=f"Menu item {item['menu_id']} is not available")

        order = Orders(
            menu_id=menu_item.id,
            quantity=int(item["quantity"]),
            table_no=payload.table_no,
            customer_ph_no=payload.customer_ph_no,
            restaurant_id=payload.restaurant_id,
            status="pending",
            order_group_id=group_id,
        )
        session.add(order)
        created.append(order)

    # ✅ Update tables table status to "occupied"
    _set_table_status(session, payload.restaurant_id, payload.table_no, "occupied")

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

    order.status = payload.status
    session.add(order)
    session.flush()  # write the status change before querying

    if payload.status == "completed":
        # Check if ALL orders for this table are now completed or cancelled
        # (excluding the current one which we just updated via flush)
        remaining_active = session.exec(
            select(Orders).where(
                Orders.restaurant_id == order.restaurant_id,
                Orders.table_no == order.table_no,
                Orders.status.notin_(["completed", "cancelled", "done"]),
                Orders.id != order_id,
            )
        ).first()

        if not remaining_active:
            # All items served — table needs bill, turn it red (bill_requested)
            _set_table_status(session, order.restaurant_id, order.table_no, "bill_requested")
        # Otherwise table stays "occupied" — more items still pending/ready

    elif payload.status == "cancelled":
        # If cancelled and no remaining active orders → free the table
        remaining_active = session.exec(
            select(Orders).where(
                Orders.restaurant_id == order.restaurant_id,
                Orders.table_no == order.table_no,
                Orders.status.notin_(["completed", "cancelled", "done"]),
                Orders.id != order_id,
            )
        ).first()
        if not remaining_active:
            _set_table_status(session, order.restaurant_id, order.table_no, "available")

    session.commit()
    session.refresh(order)
    return {"id": str(order.id), "status": order.status}