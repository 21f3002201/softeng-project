from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from database import get_session
from models import Users
from security import RoleChecker, get_current_user, get_password_hash

router = APIRouter()


@router.post(
    "/users/create",
    response_model=Users,
    dependencies=[Depends(RoleChecker(["manager"]))],
)
def create_user(user: Users, session: Session = Depends(get_session)):
    session.add(user)
    session.commit()
    session.refresh(user)
    return user
