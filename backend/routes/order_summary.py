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

@router.get("/orders/summary")
def get_order_summary(
    order_group_id: UUID = Query(...),
    session: Session = Depends(get_session),
):
    orders = session.exec(
        select(Orders).where(Orders.order_group_id == order_group_id)
    ).all()

    if not orders:
        raise HTTPException(status_code=404, detail="Order not found")

    # Fetch menu details for each order item
    items = []
    total = 0
    for order in orders:
        menu_item = session.exec(select(Menu).where(Menu.id == order.menu_id)).first()
        if menu_item:
            subtotal = menu_item.price * order.quantity
            total += subtotal
            items.append({
                "menu_id":   str(order.menu_id),
                "name":      menu_item.name,
                "price":     menu_item.price,
                "quantity":  order.quantity,
                "subtotal":  subtotal,
            })

    return {
        "order_group_id": str(order_group_id),
        "status":         "Placed — will be delivered soon 🍽️",
        "raw_status":     orders[0].status,
        "items":          items,
        "total":          total,
        "table_no":       orders[0].table_no,
        "customer_ph":    orders[0].customer_ph_no,
        "created_at":     orders[0].created_at,
    }