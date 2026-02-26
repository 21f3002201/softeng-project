""" """

from typing import Optional

from sqlmodel import Field, SQLModel


class Users(SQLModel, table=True):
    # __tablename__ will be auto infered from the classname (lowercased)
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=255)
    ph_no: str
    blocked: bool
    role_id: int = Field(foreign_key="public.Roles.id")


class role(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(sa_column_kwargs={"unique": True})
