from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from database import get_session
from models import Restaurants
from security import RoleChecker, get_current_user, get_password_hash

router = APIRouter()


@router.post("/restaurants/create", response_model=Restaurants)
def create_restaurant(restaurant: Restaurants, session: Session = Depends(get_session)):
    session.add(restaurant)
    session.commit()
    session.refresh(restaurant)
    return restaurant
