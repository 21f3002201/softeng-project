from fastapi import APIRouter, Depends
from sqlmodel import Session, select

from database import get_session
from models import Users

router = APIRouter()


@router.get("/users")
def get_users(session: Session = Depends(get_session)):
    users = session.exec(select(Users)).all()
    return users
