from fastapi import APIRouter, Depends, HTTPException, Response, status
from pydantic import BaseModel
from sqlmodel import Session, select

from database import get_session
from models import Roles, Users
from security import (
    ACCESS_TOKEN_EXPIRE_MINUTES,
    generate_access_token,
    get_current_user,
    verify_password,
)

router = APIRouter()


class LoginRequest(BaseModel):
    email: str
    password: str


@router.post("/login")
def login(
    response: Response,
    login_request: LoginRequest,
    session: Session = Depends(get_session),
):
    user = session.exec(select(Users).where(Users.email == login_request.email)).first()
    if not user or not verify_password(login_request.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials"
        )

    role = session.exec(select(Roles).where(Roles.id == user.role_id)).first()
    role_name = role.name if role else "user"

    access_token = generate_access_token(data={"sub": str(user.id), "role": role_name})

    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        max_age=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        samesite="lax",
        secure=False,  # Set to True in production (HTTPS)
    )

    return {
        "message": "Login successful",
        "user": {
            "id": str(user.id),
            "email": user.email,
            "name": user.name,
            "role": role_name
        }
    }


@router.get("/me")
def me(
    current_user: Users = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    role = session.exec(select(Roles).where(Roles.id == current_user.role_id)).first()
    role_name = role.name if role else "user"

    return {
        "id": str(current_user.id),
        "email": current_user.email,
        "name": current_user.name,
        "role": role_name,
    }


@router.post("/logout")
def logout(response: Response):
    response.delete_cookie(key="access_token", samesite="lax")
    return {"message": "Logged out successfully"}
