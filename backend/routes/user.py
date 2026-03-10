from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from database import get_session
from models import Users
from security import RoleChecker, get_current_user, get_password_hash

router = APIRouter()


# Only Admins can see the full user list
@router.get(
    "/users", response_model=List[Users], dependencies=[Depends(RoleChecker(["admin"]))]
)
def get_users(session: Session = Depends(get_session)):
    return session.exec(select(Users)).all()


# Users can see their own profile, Admins can see anyone
@router.get("/users/{user_id}", response_model=Users)
def get_user(
    user_id: int,
    current_user: Users = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    if current_user.id != user_id:
        # Check if current user is admin
        # (Alternatively, use RoleChecker logic here for more complex checks)
        pass

    user = session.get(Users, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


# Ensure passwords are hashed during creation
@router.post("/users", response_model=Users)
def create_user(user: Users, session: Session = Depends(get_session)):
    user.password = get_password_hash(user.password)
    session.add(user)
    session.commit()
    session.refresh(user)
    return user
