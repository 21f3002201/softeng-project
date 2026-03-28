from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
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


def _resolve_role_name(session: Session, user: Users) -> str:
    if not user.role_id:
        return "customer"

    role = session.get(Roles, user.role_id)
    return role.name if role else "customer"


@router.post("/login")
async def login(
    request: Request,
    response: Response,
    session: Session = Depends(get_session),
) -> dict:
    content_type = request.headers.get("content-type", "")

    email: str | None = None
    password: str | None = None

    if "application/json" in content_type:
        payload = await request.json()
        if isinstance(payload, dict):
            email = payload.get("email")
            password = payload.get("password")
    else:
        form_data = await request.form()
        email = form_data.get("email") or form_data.get("username")
        password = form_data.get("password")

    if not email or not password:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Email and password are required",
        )

    statement = select(Users).where(Users.email == email)
    user = session.exec(statement).first()

    if not user or not user.password or not verify_password(password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    role_name = _resolve_role_name(session, user)

    access_token = generate_access_token(data={"sub": str(user.id), "role": role_name})
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=False,
        samesite="lax",
        max_age=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )

    return {
        "message": "Login successful",
        "user": {
            "id": str(user.id),
            "email": user.email,
            "name": user.name,
            "role": role_name,
        },
    }


@router.get("/me")
def get_me(
    current_user: Users = Depends(get_current_user),
    session: Session = Depends(get_session),
) -> dict:
    role_name = _resolve_role_name(session, current_user)

    return {
        "id": str(current_user.id),
        "email": current_user.email,
        "name": current_user.name,
        "role": role_name,
    }
