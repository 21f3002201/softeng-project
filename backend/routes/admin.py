from datetime import time
from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict
from sqlmodel import Session

from database import get_session
from models import Restaurants
from security import RoleChecker

router = APIRouter()


class RestaurantCreate(BaseModel):
    name: str
    address: str
    ph_no: str
    no_of_employees: int
    city: str
    state: str
    pincode: int
    email: str
    blocked: bool = False
    opening_time: time
    closing_time: time
    manager_name: str
    manager_email: str


class RestaurantRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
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


@router.post(
    "/restaurants/create",
    response_model=RestaurantRead,
    dependencies=[Depends(RoleChecker(["admin"]))],
)
def create_restaurant(
    payload: RestaurantCreate,
    session: Session = Depends(get_session),
):
    restaurant = Restaurants(**payload.model_dump())
    session.add(restaurant)
    session.commit()
    session.refresh(restaurant)
    return restaurant
