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


class OrderItemRequest(BaseModel):
    menu_id: UUID
    quantity: int
    table_no: Optional[int] = None


class PlaceOrderRequest(BaseModel):
    restaurant_id: UUID
    customer_ph: str
    orders: List[OrderItemRequest]  # JSONB — list of items


@router.post("/orders", status_code=201)
def place_order(
    payload: PlaceOrderRequest,
    session: Session = Depends(get_session),
):
    order_group_id = uuid4()  # ✅ one shared UUID for all items in this request
    created_at = datetime.now(timezone.utc)  # ✅ same timestamp for all items
    created_orders = []

    for item in payload.orders:
        # Validate menu item
        statement = select(Menu).where(
            Menu.id == item.menu_id,
            Menu.restaurant_id == payload.restaurant_id,
            Menu.is_available == True,
            Menu.is_deleted == False
        )
        menu_item = session.exec(statement).first()

        if not menu_item:
            raise HTTPException(
                status_code=404,
                detail=f"Menu item {item.menu_id} not found or unavailable"
            )

        order = Orders(
            order_group_id=order_group_id,  # ✅ same for all items
            created_at=created_at,
            menu_id=item.menu_id,
            quantity=item.quantity,
            customer_ph_no=payload.customer_ph,
            restaurant_id=payload.restaurant_id,
            table_no=item.table_no,
            status="pending"
        )
        session.add(order)
        created_orders.append(order)

    session.commit()
    [session.refresh(o) for o in created_orders]

    return {
        "message": f"Order placed successfully with {len(created_orders)} item(s)",
        "order_group_id": str(order_group_id),  # ✅ return to customer for tracking
        "orders": created_orders
    }