from typing import List

from fastapi import APIRouter, Depends
from sqlmodel import Session, select

from database import get_session
from models import Restaurants, Users
from security import RoleChecker, get_current_user

router = APIRouter()

admin_only = RoleChecker(["admin"])


@router.post("/restaurants/create", response_model=Restaurants)
def create_restaurant(
    restaurant: Restaurants,
    session: Session = Depends(get_session),
    current_user: Users = Depends(get_current_user),
    _: Users = Depends(admin_only),
):
    session.add(restaurant)
    session.commit()
    session.refresh(restaurant)
    return restaurant


@router.get("/restaurants", response_model=List[Restaurants])
def list_restaurants(
    session: Session = Depends(get_session),
    current_user: Users = Depends(get_current_user),
    _: Users = Depends(admin_only),
):
    restaurants = session.exec(select(Restaurants)).all()
    return restaurants
