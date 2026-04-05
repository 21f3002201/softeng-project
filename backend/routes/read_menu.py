from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select
from typing import List, Optional
from uuid import UUID

from models import Menu
from database import get_session

router = APIRouter()

@router.get("/menu", response_model=List[Menu])
def get_restaurant_menu(
    restaurant_id: UUID = Query(..., description="ID of the restaurant"),
    customer_ph: Optional[str] = Query(None, description="Customer phone number"),
    available_only: bool = Query(True, description="Return only available items"),
    session: Session = Depends(get_session),
):
    statement = select(Menu).where(Menu.restaurant_id == restaurant_id, Menu.is_deleted == False )


    if available_only:
        statement = statement.where(Menu.is_available == True)

    menu_items = session.exec(statement).all()

    if not menu_items:
        raise HTTPException(
            status_code=404,
            detail=f"No menu items found for restaurant_id={restaurant_id}"
        )

    return menu_items