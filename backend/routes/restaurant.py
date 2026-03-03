from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from database import get_session
from models import Restaurants

router = APIRouter()


# CREATE
@router.post("/restaurants", response_model=Restaurants)
def create_restaurant(restaurant: Restaurants, session: Session = Depends(get_session)):
    session.add(restaurant)
    session.commit()
    session.refresh(restaurant)
    return restaurant


# READ (All)
@router.get("/restaurants", response_model=List[Restaurants])
def get_restaurants(session: Session = Depends(get_session)):
    restaurants = session.exec(select(Restaurants)).all()
    return restaurants


# READ (Single)
@router.get("/restaurants/{restaurant_id}", response_model=Restaurants)
def get_restaurant(restaurant_id: int, session: Session = Depends(get_session)):
    restaurant = session.get(Restaurants, restaurant_id)
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    return restaurant


# UPDATE
@router.patch("/restaurants/{restaurant_id}", response_model=Restaurants)
def update_restaurant(
    restaurant_id: int,
    restaurant_data: Restaurants,
    session: Session = Depends(get_session),
):
    db_restaurant = session.get(Restaurants, restaurant_id)
    if not db_restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")

    # Excludeunset ensures only provided fields are updated
    data = restaurant_data.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(db_restaurant, key, value)

    session.add(db_restaurant)
    session.commit()
    session.refresh(db_restaurant)
    return db_restaurant


# DELETE
@router.delete("/restaurants/{restaurant_id}")
def delete_restaurant(restaurant_id: int, session: Session = Depends(get_session)):
    restaurant = session.get(Restaurants, restaurant_id)
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")

    session.delete(restaurant)
    session.commit()
    return {"ok": True}
