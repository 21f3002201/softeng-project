from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from database import get_session
from models import Menu

router = APIRouter()


# CREATE
@router.post("/menu", response_model=Menu)
def create_menu(menu: Menu, session: Session = Depends(get_session)):
    session.add(menu)
    session.commit()
    session.refresh(menu)
    return menu


# READ (All)
@router.get("/menu", response_model=List[Menu])
def get_menu(session: Session = Depends(get_session)):
    menu = session.exec(select(Menu)).all()
    return menu


# READ (Single)
@router.get("/menu/{menu_id}", response_model=Menu)
def get_menu(menu_id: int, session: Session = Depends(get_session)):
    menu = session.get(Menu, menu_id)
    if not menu:
        raise HTTPException(status_code=404, detail="Menu not found")
    return menu


# UPDATE
@router.patch("/menu/{menu_id}", response_model=Menu)
def update_menu(
    menu_id: int,
    menu_data: Menu,
    session: Session = Depends(get_session),
):
    db_menu = session.get(Menu, menu_id)
    if not db_menu:
        raise HTTPException(status_code=404, detail="Menu not found")

    # Excludeunset ensures only provided fields are updated
    data = menu_data.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(db_menu, key, value)

    session.add(db_menu)
    session.commit()
    session.refresh(db_menu)
    return db_menu


# DELETE
@router.delete("/menu/{menu_id}")
def delete_menu(menu_id: int, session: Session = Depends(get_session)):
    menu = session.get(Menu, menu_id)
    if not menu:
        raise HTTPException(status_code=404, detail="Menu not found")

    session.delete(menu)
    session.commit()
    return {"ok": True}
