from datetime import date, datetime, time, timezone
from decimal import Decimal
from typing import Any, Dict, Literal, Optional
from uuid import UUID, uuid4

from sqlalchemy.dialects.postgresql import JSONB
from sqlmodel import TIMESTAMP, Column, Enum, Field, Numeric, SQLModel


class Roles(SQLModel, table=True):
    id: Optional[UUID] = Field(default_factory=uuid4, primary_key=True)
    name: str = Field(sa_column_kwargs={"unique": True})


class Users(SQLModel, table=True):
    id: Optional[UUID] = Field(default_factory=uuid4, primary_key=True)
    name: str = Field(sa_column_kwargs={"unique": True})
    ph_no: str
    email: str = Field(sa_column_kwargs={"unique": True})
    password: Optional[str] = None
    blocked: bool = Field(default=False)
    address: str
    city: str
    state: str
    pincode: int
    created_at: Optional[datetime] = Field(default_factory=datetime.utcnow)
    is_deleted: Optional[bool] = Field(default=False)
    salary: Optional[Decimal] = None
    hire_date: Optional[date] = None
    status: Optional[str] = Field(default="active")
    restaurant_id: Optional[UUID] = Field(default=None, foreign_key="restaurants.id")
    role_id: Optional[UUID] = Field(default=None, foreign_key="roles.id")


class Restaurants(SQLModel, table=True):
    id: Optional[UUID] = Field(default_factory=uuid4, primary_key=True)
    name: str = Field(max_length=255)
    address: str
    ph_no: str
    no_of_employees: int
    city: str
    state: str
    pincode: int
    email: str
    blocked: bool
    opening_time: time
    closing_time: time
    tables: Dict[str, Any] = Field(default={}, sa_column=Column(JSONB))
    manager_id: Optional[str]


class Staffs(SQLModel, table=True):
    id: int = Field(foreign_key="users.id", primary_key=True)
    name: str = Field(foreign_key="users.name")
    email: str = Field(foreign_key="users.email")
    salary: int
    status: str
    hire_date: date
    role_id: int = Field(foreign_key="roles.id")
    restaurant_id: int = Field(foreign_key="restaurants.id")


class Menu(SQLModel, table=True):
    id: Optional[UUID] = Field(default_factory=uuid4, primary_key=True)
    restaurant_id: UUID = Field(foreign_key="restaurants.id")
    name: str
    description: Optional[str] = None     
    price: float                              
    is_available: bool
    image_base64: str                        
    updated_at: Optional[datetime] = None    
    is_deleted: Optional[bool] = False       
    raw_materials: Optional[dict] = Field(   
        default=None, sa_column=Column(JSONB)
    )


class Orders(SQLModel, table=True):
    id: Optional[UUID] = Field(default_factory=uuid4, primary_key=True)
    order_group_id: Optional[UUID] = None   # ✅ new field
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    menu_id: UUID = Field(foreign_key="menu.id")
    quantity: int
    customer_ph_no: str
    status: str = "pending"
    table_no: Optional[int] = None
    restaurant_id: UUID = Field(foreign_key="restaurants.id")



from sqlmodel import SQLModel, Field, Relationship
from sqlalchemy import Column, DateTime, Numeric, Boolean, Enum
from typing import Optional
from uuid import UUID, uuid4
from datetime import datetime, timezone
import enum


# ✅ Enum for payment method
class PaymentMethodEnum(str, enum.Enum):
    cash = "cash"
    card = "card"
    upi = "upi"


class Bills(SQLModel, table=True):
    __tablename__ = "bills"

    # ✅ Primary key
    id: UUID = Field(default_factory=uuid4, primary_key=True, index=True)

    # ✅ timestamps
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_column=Column(DateTime(timezone=True), nullable=False)
    )

    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_column=Column(DateTime(timezone=True), nullable=False)
    )

    # ✅ amounts
    total_amount: float = Field(
        sa_column=Column(Numeric(10, 2), nullable=False)
    )

    tax_amount: float = Field(
        sa_column=Column(Numeric(10, 2), nullable=False)
    )

    discount_amount: Optional[float] = Field(
        default=0,
        sa_column=Column(Numeric(10, 2), nullable=True)
    )

    final_amount: float = Field(
        sa_column=Column(Numeric(10, 2), nullable=False)
    )

    # ✅ FIXED ENUM (this solves your original error)
    payment_method: PaymentMethodEnum = Field(
        sa_column=Column(Enum(PaymentMethodEnum), nullable=False)
    )

    # ✅ payment status
    payment_status: bool = Field(
        default=False,
        sa_column=Column(Boolean, nullable=False)
    )

    # ✅ IMPORTANT: match your tests (NOT order_id)
    order_group_id: UUID = Field(nullable=False, index=True)
