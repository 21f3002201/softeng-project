from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select
from typing import List, Optional
from uuid import UUID

from models import Menu
from database import get_session

router = APIRouter()


@router.get("/menu/{item_id}", response_model=Menu)
def get_menu_item(
    item_id: UUID,
    restaurant_id: UUID = Query(..., description="ID of the restaurant"),
    session: Session = Depends(get_session),
):
    """
    Retrieve full details of a single menu item. No authentication required.
    """
    statement = select(Menu).where(
        Menu.id == item_id,
        Menu.restaurant_id == restaurant_id,
        Menu.is_deleted == False
    )

    item = session.exec(statement).first()

    if not item:
        raise HTTPException(
            status_code=404,
            detail=f"Menu item not found for item_id={item_id} and restaurant_id={restaurant_id}"
        )

    return item
