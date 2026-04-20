from fastapi import APIRouter, Depends, HTTPException, Response, status
from pydantic import BaseModel
from sqlmodel import Session, select

from database import get_session
from models import Roles, Users
from security import ACCESS_TOKEN_EXPIRE_MINUTES, generate_access_token, verify_password

router = APIRouter()

ALLOWED_ROLES = {"admin", "manager", "wait_staff", "kitchen_staff", "cashier"}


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
    if not user:
        print(f"[login] No user found for email: {login_request.email}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )

    pw_ok = verify_password(login_request.password, user.password)
    print(f"[login] email={login_request.email} | hash_prefix={user.password[:20]} | verify={pw_ok}")
    if not pw_ok:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )

    role = session.exec(select(Roles).where(Roles.id == user.role_id)).first()
    role_name = role.name if role else None

    if role_name not in ALLOWED_ROLES:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Access denied. Role '{role_name}' cannot log in here.",
        )

    access_token = generate_access_token(
        data={"sub": str(user.id), "role": role_name}
    )

    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        max_age=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        samesite="lax",
        secure=False,
    )

    return {
        "message":       "Login successful",
        "role":          role_name,
        "user_id":       str(user.id),
        "name":          user.name,
        "restaurant_id": str(user.restaurant_id) if user.restaurant_id else None,
    }