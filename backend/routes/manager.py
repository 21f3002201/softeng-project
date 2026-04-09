import uuid
from uuid import UUID
from typing import List, Optional
from datetime import date, datetime
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, field_validator, ConfigDict
from sqlmodel import Session, select

from database import get_session
from models import Menu, Orders, Bills, Users, Roles
from security import decode_access_token, get_password_hash

router = APIRouter(prefix="/manager", tags=["manager"])


# ─── Auth guard ───────────────────────────────────────────────────────────────

def require_manager(request: Request) -> dict:
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    payload = decode_access_token(token)
    if not payload or payload.get("role") not in ("admin", "manager"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Manager access required")
    return payload


# ─── Helper ───────────────────────────────────────────────────────────────────

def _ensure_existing_role(session: Session, role_id: Optional[UUID]) -> None:
    if role_id is None:
        return
    role = session.get(Roles, role_id)
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Role {role_id} not found",
        )


# ─── Schemas ──────────────────────────────────────────────────────────────────

class RawMaterial(BaseModel):
    name: str
    quantity: str


class MenuItemCreate(BaseModel):
    restaurant_id: uuid.UUID
    name: str
    description: Optional[str] = None
    price: float
    is_available: bool = True
    image_base64: str = ""
    raw_materials: Optional[List[RawMaterial]] = None

    @field_validator("price")
    @classmethod
    def price_must_be_positive(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("Price must be greater than 0")
        return v


class MenuItemUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    is_available: Optional[bool] = None
    image_base64: Optional[str] = None
    raw_materials: Optional[List[RawMaterial]] = None

    @field_validator("price")
    @classmethod
    def price_must_be_positive(cls, v: Optional[float]) -> Optional[float]:
        if v is not None and v <= 0:
            raise ValueError("Price must be greater than 0")
        return v


class RoleRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    name: str


class UserCreate(BaseModel):
    name: str
    ph_no: str
    email: str
    password: str
    blocked: bool = False
    address: str
    city: str
    state: str
    pincode: int
    salary: Decimal = Decimal("0")    # DB has NOT NULL constraint
    hire_date: Optional[date] = None  # will default to today() in create_user if None
    status: Optional[str] = "active"
    restaurant_id: Optional[UUID] = None
    role_id: Optional[UUID] = None


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    ph_no: str
    email: str
    blocked: bool
    address: str
    city: str
    state: str
    pincode: int
    created_at: Optional[datetime] = None
    is_deleted: Optional[bool] = None
    salary: Optional[Decimal] = None
    hire_date: Optional[date] = None
    status: Optional[str] = None
    restaurant_id: Optional[UUID] = None
    role_id: Optional[UUID] = None


class UserUpdate(BaseModel):
    ph_no: Optional[str] = None
    blocked: Optional[bool] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    pincode: Optional[int] = None
    salary: Optional[Decimal] = None
    hire_date: Optional[date] = None
    status: Optional[str] = None
    restaurant_id: Optional[UUID] = None
    role_id: Optional[UUID] = None


# ─── Menu CRUD ────────────────────────────────────────────────────────────────

@router.get("/menu")
def list_menu(
    restaurant_id: uuid.UUID,
    include_unavailable: bool = False,
    session: Session = Depends(get_session),
    _: dict = Depends(require_manager),
):
    query = select(Menu).where(
        Menu.restaurant_id == restaurant_id,
        Menu.is_deleted == False,  # noqa: E712
    )
    if not include_unavailable:
        query = query.where(Menu.is_available == True)  # noqa: E712
    items = session.exec(query.order_by(Menu.name)).all()
    return items


@router.get("/menu/{item_id}")
def get_menu_item(
    item_id: uuid.UUID,
    session: Session = Depends(get_session),
    _: dict = Depends(require_manager),
):
    item = session.get(Menu, item_id)
    if not item or item.is_deleted:
        raise HTTPException(status_code=404, detail="Menu item not found")
    return item


@router.post("/menu", status_code=status.HTTP_201_CREATED)
def create_menu_item(
    payload: MenuItemCreate,
    session: Session = Depends(get_session),
    _: dict = Depends(require_manager),
):
    data = payload.model_dump()
    if data.get("raw_materials"):
        data["raw_materials"] = [rm for rm in data["raw_materials"]]
    item = Menu(**data)
    session.add(item)
    session.commit()
    session.refresh(item)
    return item


@router.put("/menu/{item_id}")
def update_menu_item(
    item_id: uuid.UUID,
    payload: MenuItemUpdate,
    session: Session = Depends(get_session),
    _: dict = Depends(require_manager),
):
    item = session.get(Menu, item_id)
    if not item or item.is_deleted:
        raise HTTPException(status_code=404, detail="Menu item not found")

    update_data = payload.model_dump(exclude_unset=True)
    if "raw_materials" in update_data and update_data["raw_materials"] is not None:
        update_data["raw_materials"] = [
            rm if isinstance(rm, dict) else rm.model_dump()
            for rm in update_data["raw_materials"]
        ]
    for k, v in update_data.items():
        setattr(item, k, v)
    session.add(item)
    session.commit()
    session.refresh(item)
    return item


@router.delete("/menu/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_menu_item(
    item_id: uuid.UUID,
    session: Session = Depends(get_session),
    _: dict = Depends(require_manager),
):
    item = session.get(Menu, item_id)
    if not item or item.is_deleted:
        raise HTTPException(status_code=404, detail="Menu item not found")
    item.is_deleted = True
    session.add(item)
    session.commit()


@router.patch("/menu/{item_id}/toggle-availability")
def toggle_availability(
    item_id: uuid.UUID,
    session: Session = Depends(get_session),
    _: dict = Depends(require_manager),
):
    item = session.get(Menu, item_id)
    if not item or item.is_deleted:
        raise HTTPException(status_code=404, detail="Menu item not found")
    item.is_available = not item.is_available
    session.add(item)
    session.commit()
    session.refresh(item)
    return {"id": str(item.id), "is_available": item.is_available}


# ─── Past Orders (view-only) ──────────────────────────────────────────────────

@router.get("/orders/{restaurant_id}")
def get_past_orders(
    restaurant_id: uuid.UUID,
    limit: int = 50,
    session: Session = Depends(get_session),
    _: dict = Depends(require_manager),
):
    rows = session.exec(
        select(Orders, Menu.name, Menu.price)
        .join(Menu, Menu.id == Orders.menu_id)
        .where(Orders.restaurant_id == restaurant_id)
        .order_by(Orders.created_at.desc())
        .limit(limit)
    ).all()

    return [
        {
            "id":             str(r.Orders.id),
            "menu_name":      r.name,
            "price":          r.price,
            "quantity":       r.Orders.quantity,
            "amount":         r.price * r.Orders.quantity,
            "table_no":       r.Orders.table_no,
            "status":         r.Orders.status,
            "customer_ph_no": r.Orders.customer_ph_no,
            "order_group_id": str(r.Orders.order_group_id) if r.Orders.order_group_id else None,
            "created_at":     str(r.Orders.created_at),
        }
        for r in rows
    ]


# ─── Bills (view-only) ────────────────────────────────────────────────────────

@router.get("/bills/{restaurant_id}")
def get_bills(
    restaurant_id: uuid.UUID,
    limit: int = 50,
    session: Session = Depends(get_session),
    _: dict = Depends(require_manager),
):
    rows = session.exec(
        select(Bills, Orders.table_no, Orders.customer_ph_no,
               Orders.order_group_id, Orders.created_at.label("order_created_at"))
        .join(Orders, Orders.id == Bills.order_id)
        .where(Orders.restaurant_id == restaurant_id)
        .order_by(Bills.created_at.desc())
        .limit(limit)
    ).all()

    return [
        {
            "id":              str(r.Bills.id),
            "created_at":      str(r.Bills.created_at),
            "total_amount":    float(r.Bills.total_amount),
            "tax_amount":      float(r.Bills.tax_amount),
            "discount_amount": float(r.Bills.discount_amount) if r.Bills.discount_amount else 0,
            "final_amount":    float(r.Bills.final_amount),
            "payment_method":  r.Bills.payment_method,
            "payment_status":  r.Bills.payment_status,
            "order_id":        str(r.Bills.order_id),
            "table_no":        r.table_no,
            "customer_ph_no":  r.customer_ph_no,
            "order_group_id":  str(r.order_group_id) if r.order_group_id else None,
        }
        for r in rows
    ]


# ─── Dashboard stats ──────────────────────────────────────────────────────────

@router.get("/dashboard/{restaurant_id}")
def get_dashboard_stats(
    restaurant_id: uuid.UUID,
    days: int = 30,
    session: Session = Depends(get_session),
    _: dict = Depends(require_manager),
):
    from datetime import timedelta
    from sqlalchemy import cast, func, Date as SADate

    cutoff = date.today() - timedelta(days=days)

    daily_rows = session.exec(
        select(
            cast(Orders.created_at, SADate).label("day"),
            func.count(Orders.id).label("orders"),
            func.coalesce(func.sum(Orders.quantity * Menu.price), 0).label("revenue"),
        )
        .join(Menu, Menu.id == Orders.menu_id)
        .where(
            Orders.restaurant_id == restaurant_id,
            Orders.created_at >= cutoff,
            Menu.is_deleted == False,  # noqa: E712
        )
        .group_by("day")
        .order_by("day")
    ).all()

    top_items = session.exec(
        select(
            Menu.name,
            func.sum(Orders.quantity).label("qty_sold"),
            func.sum(Orders.quantity * Menu.price).label("revenue"),
        )
        .join(Orders, Orders.menu_id == Menu.id)
        .where(
            Orders.restaurant_id == restaurant_id,
            Orders.created_at >= cutoff,
            Menu.is_deleted == False,  # noqa: E712
        )
        .group_by(Menu.id, Menu.name)
        .order_by(func.sum(Orders.quantity).desc())
        .limit(8)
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
        "total_revenue": round(sum(float(r.revenue) for r in daily_rows), 2),
        "total_orders":  sum(r.orders for r in daily_rows),
        "daily": [
            {"date": str(r.day), "orders": r.orders, "revenue": float(r.revenue)}
            for r in daily_rows
        ],
        "top_items": [
            {"name": r.name, "qty_sold": int(r.qty_sold), "revenue": float(r.revenue)}
            for r in top_items
        ],
        "status_breakdown": [
            {"status": r.status, "count": r.count}
            for r in status_rows
        ],
    }


# ─── Roles (read-only) ────────────────────────────────────────────────────────

@router.get("/roles", response_model=list[RoleRead])
def list_roles(
    session: Session = Depends(get_session),
    _: dict = Depends(require_manager),
):
    return session.exec(select(Roles)).all()


# ─── User management ──────────────────────────────────────────────────────────

@router.get("/users", response_model=list[UserRead])
def list_users(
    include_deleted: bool = False,
    session: Session = Depends(get_session),
    _: dict = Depends(require_manager),
):
    statement = select(Users)
    if not include_deleted:
        statement = statement.where(
            (Users.is_deleted == False) | (Users.is_deleted.is_(None))  # noqa: E712
        )
    return session.exec(statement).all()


@router.post("/users/create", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def create_user(
    payload: UserCreate,
    session: Session = Depends(get_session),
    _: dict = Depends(require_manager),
):
    if session.exec(select(Users).where(Users.email == payload.email)).first():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,
                            detail="A user with this email already exists")
    if session.exec(select(Users).where(Users.name == payload.name)).first():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,
                            detail="A user with this name already exists")

    _ensure_existing_role(session, payload.role_id)

    user = Users(
        name=payload.name,
        ph_no=payload.ph_no,
        email=payload.email,
        password=get_password_hash(payload.password),
        blocked=payload.blocked,
        address=payload.address,
        city=payload.city,
        state=payload.state,
        pincode=payload.pincode,
        salary=payload.salary if payload.salary is not None else Decimal("0"),
        hire_date=payload.hire_date if payload.hire_date is not None else date.today(),
        status=payload.status,
        restaurant_id=payload.restaurant_id,
        role_id=payload.role_id,
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@router.patch("/users/{user_id}", response_model=UserRead)
def update_user(
    user_id: UUID,
    payload: UserUpdate,
    session: Session = Depends(get_session),
    _: dict = Depends(require_manager),
):
    user = session.get(Users, user_id)
    if not user or user.is_deleted:
        raise HTTPException(status_code=404, detail="User not found")
    _ensure_existing_role(session, payload.role_id)
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(user, key, value)
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@router.patch("/users/{user_id}/block", response_model=UserRead)
def block_user(
    user_id: UUID,
    blocked: bool,
    session: Session = Depends(get_session),
    _: dict = Depends(require_manager),
):
    user = session.get(Users, user_id)
    if not user or user.is_deleted:
        raise HTTPException(status_code=404, detail="User not found")
    user.blocked = blocked
    user.status = "blocked" if blocked else (user.status or "active")
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@router.delete("/users/{user_id}")
def soft_delete_user(
    user_id: UUID,
    session: Session = Depends(get_session),
    _: dict = Depends(require_manager),
):
    user = session.get(Users, user_id)
    if not user or user.is_deleted:
        raise HTTPException(status_code=404, detail="User not found")
    user.is_deleted = True
    user.status = "deleted"
    session.add(user)
    session.commit()
    return {"message": "User deleted", "user_id": str(user.id)}

# ─── Inventory CRUD ───────────────────────────────────────────────────────────

class InventoryCreate(BaseModel):
    restaurant_id: uuid.UUID
    item_name: str
    quantity: int
    unit: str        # matches unit_enum: "kg" | "liter" | "piece"
    reorder_level: Optional[int] = None


class InventoryUpdate(BaseModel):
    item_name: Optional[str] = None
    quantity: Optional[int] = None
    unit: Optional[str] = None
    reorder_level: Optional[int] = None


@router.get("/inventory")
def list_inventory(
    restaurant_id: uuid.UUID,
    session: Session = Depends(get_session),
    _: dict = Depends(require_manager),
):
    from models import Inventory
    items = session.exec(
        select(Inventory)
        .where(Inventory.restaurant_id == restaurant_id)
        .order_by(Inventory.item_name)
    ).all()
    return items


@router.post("/inventory", status_code=status.HTTP_201_CREATED)
def create_inventory_item(
    payload: InventoryCreate,
    session: Session = Depends(get_session),
    _: dict = Depends(require_manager),
):
    from models import Inventory
    from datetime import datetime
    item = Inventory(
        restaurant_id=payload.restaurant_id,
        item_name=payload.item_name,
        quantity=payload.quantity,
        unit=payload.unit,
        reorder_level=payload.reorder_level,
        last_updated=datetime.utcnow(),
    )
    session.add(item)
    session.commit()
    session.refresh(item)
    return item


@router.put("/inventory/{item_id}")
def update_inventory_item(
    item_id: uuid.UUID,
    payload: InventoryUpdate,
    session: Session = Depends(get_session),
    _: dict = Depends(require_manager),
):
    from models import Inventory
    from datetime import datetime
    item = session.get(Inventory, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Inventory item not found")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(item, k, v)
    item.last_updated = datetime.utcnow()
    session.add(item)
    session.commit()
    session.refresh(item)
    return item


@router.delete("/inventory/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_inventory_item(
    item_id: uuid.UUID,
    session: Session = Depends(get_session),
    _: dict = Depends(require_manager),
):
    from models import Inventory
    item = session.get(Inventory, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Inventory item not found")
    session.delete(item)
    session.commit()