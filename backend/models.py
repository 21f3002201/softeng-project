from datetime import date, time
from typing import Optional

from sqlmodel import Field, SQLModel


class Roles(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(sa_column_kwargs={"unique": True})


class Users(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=255)
    ph_no: str
    email: str
    password: str
    blocked: bool
    role_id: int = Field(foreign_key="roles.id")
    address: str
    city: str
    state: str
    pincode: int


class Restaurants(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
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
    manager_name: str
    manager_email: str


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
