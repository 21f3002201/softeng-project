import uuid
from datetime import datetime, time
from typing import Optional, Any
from sqlmodel import Field, SQLModel
from sqlalchemy import text
from sqlalchemy.dialects.postgresql import JSONB, UUID as PG_UUID
import sqlalchemy as sa


# ─── Roles ────────────────────────────────────────────────────────────────────

class Roles(SQLModel, table=True):
    __tablename__ = "roles"

    id: uuid.UUID = Field(
        default_factory=uuid.uuid4,
        sa_column=sa.Column(PG_UUID(as_uuid=True), primary_key=True,
                            server_default=text("gen_random_uuid()"))
    )
    name: str
    created_at: Optional[datetime] = Field(
        default=None,
        sa_column=sa.Column(sa.TIMESTAMP(timezone=True),
                            server_default=text("now()"))
    )


# ─── Users ────────────────────────────────────────────────────────────────────

class Users(SQLModel, table=True):
    __tablename__ = "users"

    id: uuid.UUID = Field(
        default_factory=uuid.uuid4,
        sa_column=sa.Column(PG_UUID(as_uuid=True), primary_key=True,
                            server_default=text("gen_random_uuid()"))
    )
    name: str
    ph_no: str
    created_at: Optional[datetime] = Field(
        default=None,
        sa_column=sa.Column(sa.TIMESTAMP(timezone=True),
                            server_default=text("now()"))
    )
    blocked: bool = False
    email: str
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    pincode: Optional[str] = None
    is_deleted: bool = False
    password: str
    salary: Optional[float] = None
    hire_date: Optional[str] = None
    status: Optional[str] = None
    restaurant_id: Optional[uuid.UUID] = Field(
        default=None,
        sa_column=sa.Column(PG_UUID(as_uuid=True),
                            sa.ForeignKey("restaurants.id"), nullable=True)
    )
    role_id: uuid.UUID = Field(
        sa_column=sa.Column(PG_UUID(as_uuid=True),
                            sa.ForeignKey("roles.id"), nullable=False)
    )


# ─── Restaurants ──────────────────────────────────────────────────────────────

class Restaurants(SQLModel, table=True):
    __tablename__ = "restaurants"

    id: uuid.UUID = Field(
        default_factory=uuid.uuid4,
        sa_column=sa.Column(PG_UUID(as_uuid=True), primary_key=True,
                            server_default=text("gen_random_uuid()"))
    )
    name: str
    address: str
    ph_no: str
    no_of_employees: int = 0
    created_at: Optional[datetime] = Field(
        default=None,
        sa_column=sa.Column(sa.TIMESTAMP(timezone=True),
                            server_default=text("now()"))
    )
    blocked: bool = False
    city: str
    state: str
    pincode: int
    email: str
    opening_time: Optional[time] = None
    closing_time: Optional[time] = None
    tables: Optional[Any] = Field(
        default=None,
        sa_column=sa.Column(JSONB, nullable=True)
    )
    manager_id: Optional[uuid.UUID] = Field(
        default=None,
        sa_column=sa.Column(PG_UUID(as_uuid=True), nullable=True)
    )


# ─── Menu ─────────────────────────────────────────────────────────────────────

class Menu(SQLModel, table=True):
    __tablename__ = "menu"

    id: uuid.UUID = Field(
        default_factory=uuid.uuid4,
        sa_column=sa.Column(PG_UUID(as_uuid=True), primary_key=True,
                            server_default=text("gen_random_uuid()"))
    )
    restaurant_id: uuid.UUID = Field(
        sa_column=sa.Column(PG_UUID(as_uuid=True),
                            sa.ForeignKey("restaurants.id"),
                            nullable=False, index=True)
    )
    name: str
    description: Optional[str] = None
    price: float
    is_available: bool = True
    image_base64: str = ""
    updated_at: Optional[datetime] = Field(
        default=None,
        sa_column=sa.Column(sa.TIMESTAMP(timezone=True),
                            server_default=text("now()"),
                            onupdate=datetime.utcnow)
    )
    is_deleted: bool = False
    # JSONB — can be list [{name, quantity}] or dict {ingredients: [...]}
    raw_materials: Optional[Any] = Field(
        default=None,
        sa_column=sa.Column(JSONB, nullable=True)
    )



# ─── Tables ───────────────────────────────────────────────────────────────────

class Tables(SQLModel, table=True):
    __tablename__ = "tables"

    id: uuid.UUID = Field(
        default_factory=uuid.uuid4,
        sa_column=sa.Column(PG_UUID(as_uuid=True), primary_key=True,
                            server_default=text("gen_random_uuid()"))
    )
    restaurant_id: uuid.UUID = Field(
        sa_column=sa.Column(PG_UUID(as_uuid=True),
                            sa.ForeignKey("restaurants.id"), nullable=False)
    )
    table_no: int
    status: str = "available"  # "available" | "occupied"


# ─── Orders ───────────────────────────────────────────────────────────────────

class Orders(SQLModel, table=True):
    __tablename__ = "orders"

    id: uuid.UUID = Field(
        default_factory=uuid.uuid4,
        sa_column=sa.Column(PG_UUID(as_uuid=True), primary_key=True,
                            server_default=text("gen_random_uuid()"))
    )
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        sa_column=sa.Column(sa.TIMESTAMP(timezone=True),
                            server_default=text("now()"), nullable=False)
    )
    menu_id: uuid.UUID = Field(
        sa_column=sa.Column(PG_UUID(as_uuid=True),
                            sa.ForeignKey("menu.id"), nullable=False)
    )
    quantity: int
    customer_ph_no: str
    status: str
    table_no: Optional[int] = None
    restaurant_id: uuid.UUID = Field(
        sa_column=sa.Column(PG_UUID(as_uuid=True),
                            sa.ForeignKey("restaurants.id"), nullable=False)
    )
    order_group_id: Optional[uuid.UUID] = Field(
        default=None,
        sa_column=sa.Column(PG_UUID(as_uuid=True), nullable=True)
    )



# ─── Feedback ─────────────────────────────────────────────────────────────────

class Feedback(SQLModel, table=True):
    __tablename__ = "feedback"

    id: uuid.UUID = Field(
        default_factory=uuid.uuid4,
        sa_column=sa.Column(PG_UUID(as_uuid=True), primary_key=True,
                            server_default=text("gen_random_uuid()"))
    )
    restaurant_id: uuid.UUID = Field(
        sa_column=sa.Column(PG_UUID(as_uuid=True),
                            sa.ForeignKey("restaurants.id"), nullable=False)
    )
    table_no: int
    order_group_id: Optional[uuid.UUID] = Field(
        default=None,
        sa_column=sa.Column(PG_UUID(as_uuid=True), nullable=True)
    )
    rating: Optional[int] = None     # 1-5
    comment: Optional[str] = None
    created_at: Optional[datetime] = Field(
        default=None,
        sa_column=sa.Column(sa.TIMESTAMP(timezone=True), server_default=text("now()"))
    )



# ─── Bills ────────────────────────────────────────────────────────────────────

class Bills(SQLModel, table=True):
    __tablename__ = "bills"

    id: uuid.UUID = Field(
        default_factory=uuid.uuid4,
        sa_column=sa.Column(PG_UUID(as_uuid=True), primary_key=True,
                            server_default=text("gen_random_uuid()"))
    )
    created_at: Optional[datetime] = Field(
        default=None,
        sa_column=sa.Column(sa.TIMESTAMP(timezone=True), server_default=text("now()"))
    )
    total_amount: float
    tax_amount: float
    discount_amount: Optional[float] = None
    final_amount: float
    payment_method: str   # payment_method_enum in DB
    payment_status: bool = False
    updated_at: Optional[datetime] = Field(
        default=None,
        sa_column=sa.Column(sa.TIMESTAMP(timezone=True), server_default=text("now()"))
    )
    order_id: uuid.UUID = Field(
        sa_column=sa.Column(PG_UUID(as_uuid=True),
                            sa.ForeignKey("orders.id"), nullable=False)
    )


# ─── Inventory ────────────────────────────────────────────────────────────────

class Inventory(SQLModel, table=True):
    __tablename__ = "inventory"

    id: uuid.UUID = Field(
        default_factory=uuid.uuid4,
        sa_column=sa.Column(PG_UUID(as_uuid=True), primary_key=True,
                            server_default=text("gen_random_uuid()"))
    )
    restaurant_id: uuid.UUID = Field(
        sa_column=sa.Column(PG_UUID(as_uuid=True),
                            sa.ForeignKey("restaurants.id"), nullable=False)
    )
    item_name: str
    quantity: int
    unit: str  # unit_enum in DB
    reorder_level: Optional[int] = None
    last_updated: Optional[datetime] = None