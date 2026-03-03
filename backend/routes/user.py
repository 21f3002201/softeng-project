from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from database import get_session
from models import Users

router = APIRouter()


# CREATE
@router.post("/users", response_model=Users)
def create_user(user: Users, session: Session = Depends(get_session)):
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


# READ (All)
@router.get("/users", response_model=List[Users])
def get_users(session: Session = Depends(get_session)):
    users = session.exec(select(Users)).all()
    return users


# READ (Single)
@router.get("/users/{user_id}", response_model=Users)
def get_user(user_id: int, session: Session = Depends(get_session)):
    user = session.get(Users, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


# UPDATE
@router.patch("/users/{user_id}", response_model=Users)
def update_user(
    user_id: int, user_data: Users, session: Session = Depends(get_session)
):
    db_user = session.get(Users, user_id)
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")

    # Excludeunset ensures only provided fields are updated
    data = user_data.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(db_user, key, value)

    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return db_user


# DELETE
@router.delete("/users/{user_id}")
def delete_user(user_id: int, session: Session = Depends(get_session)):
    user = session.get(Users, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    session.delete(user)
    session.commit()
    return {"ok": True}
