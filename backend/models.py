from datetime import time
from typing import Optional

from sqlmodel import Field, SQLModel


class Roles(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(sa_column_kwargs={"unique": True})


class Users(SQLModel, table=True):
    # __tablename__ will be auto infered from the classname (lowercased)
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=255)
    ph_no: str
    email: str
    blocked: bool
    role_id: int = Field(foreign_key="roles.id")
    address: str
    city: str
    state: str
    pincode: int


class Restaurants(SQLModel, table=True):
    # __tablename__ will be auto infered from the classname (lowercased)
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
