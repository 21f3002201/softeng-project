import uuid
from datetime import date, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel
from sqlalchemy import cast, func, Date as SADate
from sqlmodel import Session, select

from database import get_session
from models import Menu, Orders, Restaurants
from security import decode_access_token

router = APIRouter(prefix="/admin", tags=["admin"])


# ─── Auth guard ───────────────────────────────────────────────────────────────

def require_admin(request: Request) -> dict:
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="Not authenticated")
    payload = decode_access_token(token)
    if not payload or payload.get("role") != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Admin access required")
    return payload


# ─── Schemas ──────────────────────────────────────────────────────────────────

class RestaurantCreate(BaseModel):
    name: str
    address: str
    ph_no: str
    email: str
    city: str
    state: str
    pincode: int
    no_of_employees: int = 0
    opening_time: Optional[str] = None   # "HH:MM"
    closing_time: Optional[str] = None
    blocked: bool = False


class RestaurantUpdate(BaseModel):
    name: Optional[str] = None
    address: Optional[str] = None
    ph_no: Optional[str] = None
    email: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    pincode: Optional[int] = None
    no_of_employees: Optional[int] = None
    opening_time: Optional[str] = None
    closing_time: Optional[str] = None
    blocked: Optional[bool] = None


# ─── Restaurant CRUD ──────────────────────────────────────────────────────────

@router.get("/restaurants")
def list_restaurants(
    session: Session = Depends(get_session),
    _: dict = Depends(require_admin),
):
    rows = session.exec(select(Restaurants)).all()
    return [_serialize_restaurant(r) for r in rows]


@router.get("/restaurants/{restaurant_id}")
def get_restaurant(
    restaurant_id: uuid.UUID,
    session: Session = Depends(get_session),
    _: dict = Depends(require_admin),
):
    r = session.get(Restaurants, restaurant_id)
    if not r:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    return _serialize_restaurant(r)


@router.post("/restaurants", status_code=status.HTTP_201_CREATED)
def create_restaurant(
    payload: RestaurantCreate,
    session: Session = Depends(get_session),
    _: dict = Depends(require_admin),
):
    data = payload.model_dump()
    # Convert time strings to time objects
    from datetime import time as dt_time
    if data.get("opening_time"):
        h, m = data["opening_time"].split(":")
        data["opening_time"] = dt_time(int(h), int(m))
    if data.get("closing_time"):
        h, m = data["closing_time"].split(":")
        data["closing_time"] = dt_time(int(h), int(m))

    r = Restaurants(**data)
    session.add(r)
    session.commit()
    session.refresh(r)
    return _serialize_restaurant(r)


@router.put("/restaurants/{restaurant_id}")
def update_restaurant(
    restaurant_id: uuid.UUID,
    payload: RestaurantUpdate,
    session: Session = Depends(get_session),
    _: dict = Depends(require_admin),
):
    r = session.get(Restaurants, restaurant_id)
    if not r:
        raise HTTPException(status_code=404, detail="Restaurant not found")

    from datetime import time as dt_time
    data = payload.model_dump(exclude_unset=True)
    if data.get("opening_time"):
        h, m = data["opening_time"].split(":")
        data["opening_time"] = dt_time(int(h), int(m))
    if data.get("closing_time"):
        h, m = data["closing_time"].split(":")
        data["closing_time"] = dt_time(int(h), int(m))

    for k, v in data.items():
        setattr(r, k, v)

    session.add(r)
    session.commit()
    session.refresh(r)
    return _serialize_restaurant(r)


@router.delete("/restaurants/{restaurant_id}",
               status_code=status.HTTP_204_NO_CONTENT)
def delete_restaurant(
    restaurant_id: uuid.UUID,
    session: Session = Depends(get_session),
    _: dict = Depends(require_admin),
):
    r = session.get(Restaurants, restaurant_id)
    if not r:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    session.delete(r)
    session.commit()


def _serialize_restaurant(r: Restaurants) -> dict:
    return {
        "id":             str(r.id),
        "name":           r.name,
        "address":        r.address,
        "ph_no":          r.ph_no,
        "email":          r.email,
        "city":           r.city,
        "state":          r.state,
        "pincode":        r.pincode,
        "no_of_employees": r.no_of_employees,
        "blocked":        r.blocked,
        "opening_time":   str(r.opening_time) if r.opening_time else None,
        "closing_time":   str(r.closing_time) if r.closing_time else None,
        "manager_id":     str(r.manager_id) if r.manager_id else None,
        "created_at":     str(r.created_at) if r.created_at else None,
    }


# ─── Sales summary (all restaurants) ─────────────────────────────────────────

@router.get("/sales/summary")
def sales_summary(
    session: Session = Depends(get_session),
    _: dict = Depends(require_admin),
):
    rows = session.exec(
        select(
            Restaurants.id,
            Restaurants.name,
            Restaurants.city,
            Restaurants.blocked,
            func.count(Orders.id).label("order_count"),
            func.coalesce(
                func.sum(Orders.quantity * Menu.price), 0
            ).label("revenue"),
        )
        .join(Orders, Orders.restaurant_id == Restaurants.id, isouter=True)
        .join(Menu, Menu.id == Orders.menu_id, isouter=True)
        .where((Menu.is_deleted == False) | (Menu.id == None))  # noqa: E712
        .group_by(
            Restaurants.id, Restaurants.name,
            Restaurants.city, Restaurants.blocked,
        )
        .order_by(
            func.coalesce(func.sum(Orders.quantity * Menu.price), 0).desc()
        )
    ).all()

    return [
        {
            "id":          str(r.id),
            "name":        r.name,
            "city":        r.city,
            "blocked":     r.blocked,
            "order_count": r.order_count,
            "revenue":     float(r.revenue),
        }
        for r in rows
    ]


@router.get("/sales/daily")
def daily_sales(
    days: int = 30,
    restaurant_id: Optional[uuid.UUID] = None,
    session: Session = Depends(get_session),
    _: dict = Depends(require_admin),
):
    cutoff = date.today() - timedelta(days=days)

    query = (
        select(
            cast(Orders.created_at, SADate).label("day"),
            func.count(Orders.id).label("orders"),
            func.coalesce(
                func.sum(Orders.quantity * Menu.price), 0
            ).label("revenue"),
        )
        .join(Menu, Menu.id == Orders.menu_id)
        .where(
            Orders.created_at >= cutoff,
            Menu.is_deleted == False,  # noqa: E712
        )
        .group_by("day")
        .order_by("day")
    )

    if restaurant_id:
        query = query.where(Orders.restaurant_id == restaurant_id)

    rows = session.exec(query).all()
    return [
        {"date": str(r.day), "orders": r.orders, "revenue": float(r.revenue)}
        for r in rows
    ]


@router.get("/sales/restaurant/{restaurant_id}")
def restaurant_sales_detail(
    restaurant_id: uuid.UUID,
    days: int = 30,
    session: Session = Depends(get_session),
    _: dict = Depends(require_admin),
):
    cutoff = date.today() - timedelta(days=days)

    top_items = session.exec(
        select(
            Menu.name,
            func.sum(Orders.quantity).label("qty_sold"),
            func.sum(Orders.quantity * Menu.price).label("item_revenue"),
        )
        .join(Orders, Orders.menu_id == Menu.id)
        .where(
            Orders.restaurant_id == restaurant_id,
            Orders.created_at >= cutoff,
            Menu.is_deleted == False,  # noqa: E712
        )
        .group_by(Menu.id, Menu.name)
        .order_by(func.sum(Orders.quantity).desc())
        .limit(10)
    ).all()

    status_rows = session.exec(
        select(Orders.status, func.count(Orders.id).label("count"))
        .where(
            Orders.restaurant_id == restaurant_id,
            Orders.created_at >= cutoff,
        )
        .group_by(Orders.status)
    ).all()

    return {
        "top_items": [
            {"name": r.name, "qty_sold": int(r.qty_sold),
             "revenue": float(r.item_revenue)}
            for r in top_items
        ],
        "status_breakdown": [
            {"status": r.status, "count": r.count} for r in status_rows
        ],
    }