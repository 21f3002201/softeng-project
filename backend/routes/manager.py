import uuid
from datetime import date, datetime, timedelta
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, field_validator
from sqlalchemy import cast, func, Date as SADate
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select

from database import get_session
from models import Inventory, Menu, Orders, Roles, Users
from security import decode_access_token, hash_password

router = APIRouter(prefix="/manager", tags=["manager"])

ALLOWED_INVENTORY_UNITS = {"kg", "liter", "piece"}
INVENTORY_UNIT_ALIASES = {
    "l": "liter",
    "ltr": "liter",
    "litre": "liter",
    "pc": "piece",
    "pcs": "piece",
    "pieces": "piece",
}


def normalize_inventory_unit(value: str) -> str:
    unit = value.strip().lower()
    unit = INVENTORY_UNIT_ALIASES.get(unit, unit)
    if unit not in ALLOWED_INVENTORY_UNITS:
        allowed = ", ".join(sorted(ALLOWED_INVENTORY_UNITS))
        raise HTTPException(status_code=400, detail=f"Invalid unit. Allowed units: {allowed}")
    return unit


# ─── Auth guard ───────────────────────────────────────────────────────────────

def require_manager(request: Request) -> dict:
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    payload = decode_access_token(token)
    if not payload or payload.get("role") not in ("admin", "manager"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Manager access required")
    return payload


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


class StaffCreate(BaseModel):
    restaurant_id: uuid.UUID
    name: str
    email: str
    password: str
    ph_no: str
    role_name: str


class StaffUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    password: Optional[str] = None
    ph_no: Optional[str] = None
    role_name: Optional[str] = None


class InventoryItemCreate(BaseModel):
    restaurant_id: uuid.UUID
    item_name: str
    quantity: int
    unit: str
    reorder_level: Optional[int] = None

    @field_validator("quantity")
    @classmethod
    def quantity_non_negative(cls, v: int) -> int:
        if v < 0:
            raise ValueError("Quantity cannot be negative")
        return v

    @field_validator("reorder_level")
    @classmethod
    def reorder_level_non_negative(cls, v: Optional[int]) -> Optional[int]:
        if v is not None and v < 0:
            raise ValueError("Reorder level cannot be negative")
        return v


class InventoryItemUpdate(BaseModel):
    item_name: Optional[str] = None
    quantity: Optional[int] = None
    unit: Optional[str] = None
    reorder_level: Optional[int] = None

    @field_validator("quantity")
    @classmethod
    def quantity_non_negative(cls, v: Optional[int]) -> Optional[int]:
        if v is not None and v < 0:
            raise ValueError("Quantity cannot be negative")
        return v

    @field_validator("reorder_level")
    @classmethod
    def reorder_level_non_negative(cls, v: Optional[int]) -> Optional[int]:
        if v is not None and v < 0:
            raise ValueError("Reorder level cannot be negative")
        return v


ALLOWED_MANAGER_STAFF_ROLES = {"manager", "wait_staff", "kitchen_staff", "biller", "cashier"}


@router.get("/roles")
def list_manager_roles(
    session: Session = Depends(get_session),
    _: dict = Depends(require_manager),
):
    rows = session.exec(select(Roles).where(Roles.name.in_(ALLOWED_MANAGER_STAFF_ROLES))).all()
    return [{"id": str(r.id), "name": r.name} for r in rows]


@router.get("/staff")
def list_staff(
    restaurant_id: uuid.UUID,
    session: Session = Depends(get_session),
    _: dict = Depends(require_manager),
):
    rows = session.exec(
        select(Users, Roles.name)
        .join(Roles, Roles.id == Users.role_id)
        .where(
            Users.restaurant_id == restaurant_id,
            Users.is_deleted == False,  # noqa: E712
            Roles.name.in_(ALLOWED_MANAGER_STAFF_ROLES),
        )
        .order_by(Users.name)
    ).all()

    return [
        {
            "id": str(row.Users.id),
            "name": row.Users.name,
            "email": row.Users.email,
            "ph_no": row.Users.ph_no,
            "blocked": row.Users.blocked,
            "status": row.Users.status,
            "role": row.name,
            "restaurant_id": str(row.Users.restaurant_id) if row.Users.restaurant_id else None,
        }
        for row in rows
    ]


@router.post("/staff", status_code=status.HTTP_201_CREATED)
def create_staff(
    payload: StaffCreate,
    session: Session = Depends(get_session),
    _: dict = Depends(require_manager),
):
    if payload.role_name not in ALLOWED_MANAGER_STAFF_ROLES:
        raise HTTPException(status_code=400, detail="Unsupported role for manager staff creation")

    role = session.exec(select(Roles).where(Roles.name == payload.role_name)).first()
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")

    existing = session.exec(select(Users).where(Users.email == payload.email)).first()
    if existing:
        raise HTTPException(status_code=409, detail="Email already exists")

    duplicate_name = session.exec(select(Users).where(Users.name == payload.name)).first()
    if duplicate_name:
        raise HTTPException(status_code=409, detail="Name already exists")

    user = Users(
        name=payload.name,
        email=payload.email,
        ph_no=payload.ph_no,
        address="",
        city="",
        state="",
        pincode="0",
        password=hash_password(payload.password),
        salary=0,
        hire_date=date.today().isoformat(),
        role_id=role.id,
        restaurant_id=payload.restaurant_id,
        blocked=False,
        status="active",
        is_deleted=False,
    )
    session.add(user)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(status_code=409, detail="Staff conflicts with existing unique fields")
    session.refresh(user)

    return {
        "id": str(user.id),
        "name": user.name,
        "email": user.email,
        "ph_no": user.ph_no,
        "role": payload.role_name,
        "restaurant_id": str(user.restaurant_id) if user.restaurant_id else None,
    }


@router.put("/staff/{staff_id}")
def update_staff(
    staff_id: uuid.UUID,
    payload: StaffUpdate,
    session: Session = Depends(get_session),
    _: dict = Depends(require_manager),
):
    staff = session.get(Users, staff_id)
    if not staff or staff.is_deleted:
        raise HTTPException(status_code=404, detail="Staff member not found")

    update_data = payload.model_dump(exclude_unset=True)
    role_name = update_data.pop("role_name", None)

    if role_name is not None:
        if role_name not in ALLOWED_MANAGER_STAFF_ROLES:
            raise HTTPException(status_code=400, detail="Unsupported role for manager staff update")
        role = session.exec(select(Roles).where(Roles.name == role_name)).first()
        if not role:
            raise HTTPException(status_code=404, detail="Role not found")
        staff.role_id = role.id

    if "email" in update_data:
        new_email = str(update_data["email"]).strip()
        if not new_email:
            raise HTTPException(status_code=400, detail="Email is required")
        duplicate = session.exec(
            select(Users).where(Users.email == new_email, Users.id != staff_id)
        ).first()
        if duplicate:
            raise HTTPException(status_code=409, detail="Email already exists")
        staff.email = new_email

    if "name" in update_data:
        new_name = str(update_data["name"]).strip()
        if not new_name:
            raise HTTPException(status_code=400, detail="Name is required")
        duplicate_name = session.exec(
            select(Users).where(Users.name == new_name, Users.id != staff_id)
        ).first()
        if duplicate_name:
            raise HTTPException(status_code=409, detail="Name already exists")
        staff.name = new_name
    if "ph_no" in update_data:
        staff.ph_no = str(update_data["ph_no"]).strip()
    if "password" in update_data and update_data["password"]:
        staff.password = hash_password(str(update_data["password"]))

    session.add(staff)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(status_code=409, detail="Staff conflicts with existing unique fields")
    session.refresh(staff)

    role = session.exec(select(Roles).where(Roles.id == staff.role_id)).first()
    return {
        "id": str(staff.id),
        "name": staff.name,
        "email": staff.email,
        "ph_no": staff.ph_no,
        "blocked": staff.blocked,
        "status": staff.status,
        "role": role.name if role else None,
        "restaurant_id": str(staff.restaurant_id) if staff.restaurant_id else None,
    }


@router.patch("/staff/{staff_id}/block")
def block_staff(
    staff_id: uuid.UUID,
    session: Session = Depends(get_session),
    _: dict = Depends(require_manager),
):
    staff = session.get(Users, staff_id)
    if not staff or staff.is_deleted:
        raise HTTPException(status_code=404, detail="Staff member not found")

    staff.blocked = True
    staff.status = "blocked"
    session.add(staff)
    session.commit()
    session.refresh(staff)

    return {"id": str(staff.id), "blocked": staff.blocked, "status": staff.status}


@router.patch("/staff/{staff_id}/unblock")
def unblock_staff(
    staff_id: uuid.UUID,
    session: Session = Depends(get_session),
    _: dict = Depends(require_manager),
):
    staff = session.get(Users, staff_id)
    if not staff or staff.is_deleted:
        raise HTTPException(status_code=404, detail="Staff member not found")

    staff.blocked = False
    staff.status = "active"
    session.add(staff)
    session.commit()
    session.refresh(staff)

    return {"id": str(staff.id), "blocked": staff.blocked, "status": staff.status}


@router.delete("/staff/{staff_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_staff(
    staff_id: uuid.UUID,
    session: Session = Depends(get_session),
    _: dict = Depends(require_manager),
):
    staff = session.get(Users, staff_id)
    if not staff or staff.is_deleted:
        raise HTTPException(status_code=404, detail="Staff member not found")

    staff.is_deleted = True
    staff.blocked = True
    staff.status = "deleted"
    session.add(staff)
    session.commit()


@router.get("/inventory")
def list_inventory(
    restaurant_id: uuid.UUID,
    session: Session = Depends(get_session),
    _: dict = Depends(require_manager),
):
    rows = session.exec(
        select(Inventory)
        .where(Inventory.restaurant_id == restaurant_id)
        .order_by(Inventory.item_name)
    ).all()
    return rows


@router.post("/inventory", status_code=status.HTTP_201_CREATED)
def create_inventory_item(
    payload: InventoryItemCreate,
    session: Session = Depends(get_session),
    _: dict = Depends(require_manager),
):
    data = payload.model_dump()
    data["item_name"] = data["item_name"].strip()
    data["unit"] = normalize_inventory_unit(data["unit"])
    data["last_updated"] = datetime.utcnow()

    if not data["item_name"]:
        raise HTTPException(status_code=400, detail="Item name is required")
    item = Inventory(**data)
    session.add(item)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(status_code=409, detail="Inventory item conflicts with existing data")
    session.refresh(item)
    return item


@router.put("/inventory/{inventory_id}")
def update_inventory_item(
    inventory_id: uuid.UUID,
    payload: InventoryItemUpdate,
    session: Session = Depends(get_session),
    _: dict = Depends(require_manager),
):
    item = session.get(Inventory, inventory_id)
    if not item:
        raise HTTPException(status_code=404, detail="Inventory item not found")

    update_data = payload.model_dump(exclude_unset=True)
    if "item_name" in update_data:
        update_data["item_name"] = str(update_data["item_name"]).strip()
        if not update_data["item_name"]:
            raise HTTPException(status_code=400, detail="Item name is required")
    if "unit" in update_data:
        update_data["unit"] = normalize_inventory_unit(str(update_data["unit"]))

    for k, v in update_data.items():
        setattr(item, k, v)
    item.last_updated = datetime.utcnow()

    session.add(item)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(status_code=409, detail="Inventory item conflicts with existing data")
    session.refresh(item)
    return item


@router.delete("/inventory/{inventory_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_inventory_item(
    inventory_id: uuid.UUID,
    session: Session = Depends(get_session),
    _: dict = Depends(require_manager),
):
    item = session.get(Inventory, inventory_id)
    if not item:
        raise HTTPException(status_code=404, detail="Inventory item not found")
    session.delete(item)
    session.commit()


# ─── Menu CRUD ────────────────────────────────────────────────────────────────

@router.get("/menu")
def list_menu(
    restaurant_id: uuid.UUID,
    include_unavailable: bool = False,
    session: Session = Depends(get_session),
    _: dict = Depends(require_manager),
):
    """
    Returns all non-deleted menu items for a restaurant.
    Pass ?include_unavailable=true to also fetch unavailable items.
    """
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
    # Convert RawMaterial objects → plain dicts for JSONB storage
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

    # Convert RawMaterial objects → plain dicts for JSONB storage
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
    """Soft-delete — sets is_deleted = True, never removes the row."""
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
    """Quickly flip is_available without a full PUT."""
    item = session.get(Menu, item_id)
    if not item or item.is_deleted:
        raise HTTPException(status_code=404, detail="Menu item not found")

    item.is_available = not item.is_available
    session.add(item)
    session.commit()
    session.refresh(item)
    return {"id": str(item.id), "is_available": item.is_available}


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
            "id": str(r.Orders.id),
            "menu_name": r.name,
            "price": float(r.price),
            "quantity": r.Orders.quantity,
            "amount": float(r.price * r.Orders.quantity),
            "table_no": r.Orders.table_no,
            "status": r.Orders.status,
            "customer_ph_no": r.Orders.customer_ph_no,
            "order_group_id": str(r.Orders.order_group_id) if r.Orders.order_group_id else None,
            "created_at": str(r.Orders.created_at),
        }
        for r in rows
    ]


@router.get("/bills/{restaurant_id}")
def get_bills(
    restaurant_id: uuid.UUID,
    limit: int = 50,
    session: Session = Depends(get_session),
    _: dict = Depends(require_manager),
):
    rows = session.exec(
        select(Orders, Menu.price)
        .join(Menu, Menu.id == Orders.menu_id)
        .where(Orders.restaurant_id == restaurant_id)
        .order_by(Orders.created_at.desc())
        .limit(limit)
    ).all()

    bills = []
    for r in rows:
        total = float(r.Orders.quantity * r.price)
        tax = round(total * 0.05, 2)
        discount = 0.0
        final = round(total + tax - discount, 2)
        bills.append(
            {
                "id": str(r.Orders.id),
                "created_at": str(r.Orders.created_at),
                "total_amount": total,
                "tax_amount": tax,
                "discount_amount": discount,
                "final_amount": final,
                "payment_method": "cash",
                "payment_status": r.Orders.status == "paid",
                "order_id": str(r.Orders.id),
                "table_no": r.Orders.table_no,
                "customer_ph_no": r.Orders.customer_ph_no,
                "order_group_id": str(r.Orders.order_group_id) if r.Orders.order_group_id else None,
            }
        )

    return bills


@router.get("/dashboard/{restaurant_id}")
def get_dashboard_stats(
    restaurant_id: uuid.UUID,
    days: int = 30,
    session: Session = Depends(get_session),
    _: dict = Depends(require_manager),
):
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

    total_revenue = sum(float(r.revenue) for r in daily_rows)
    total_orders = sum(r.orders for r in daily_rows)

    return {
        "total_revenue": round(total_revenue, 2),
        "total_orders": total_orders,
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