from datetime import date, datetime, time
from decimal import Decimal
from typing import Any, Dict, Optional
from uuid import UUID, uuid4
import os

from sqlalchemy import JSON
from sqlalchemy.dialects.postgresql import JSONB
from sqlmodel import Column, Field, SQLModel

# Use JSONB for PostgreSQL, JSON for SQLite
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./dev.db")
if "postgresql" in DATABASE_URL:
    JSON_TYPE = JSONB
else:
    JSON_TYPE = JSON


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
    tables: Dict[str, Any] = Field(default={}, sa_column=Column(JSON_TYPE))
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
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    description: str
    price: int
    is_available: bool
    image_url: str
    restaurant_id: int = Field(foreign_key="restaurants.id")
