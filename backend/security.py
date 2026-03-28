from datetime import datetime, timedelta, timezone
from typing import List
from uuid import UUID

import jwt
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer
from pwdlib import PasswordHash
from sqlmodel import Session

from config import config
from database import get_session
from models import Roles, Users

# Config values from .env
# ACCESS_TOKEN_EXPIRE_MINUTES = int(config.get("ACCESS_TOKEN_EXPIRE_MINUTES", 30))
raw_ACCESS_TOKEN_EXPIRE_MINUTES = config.get("ACCESS_TOKEN_EXPIRE_MINUTES", 30)
assert raw_ACCESS_TOKEN_EXPIRE_MINUTES is not None
ACCESS_TOKEN_EXPIRE_MINUTES = int(raw_ACCESS_TOKEN_EXPIRE_MINUTES)
JWT_SECRET_KEY = (
    config.get("SECRET_KEY")
    or "dev-secret-key-change-me-at-least-32-chars"
)
JWT_ALGORITHM = config.get("JWT_ALGORITHM", "HS256")
assert JWT_ALGORITHM is not None
password_hash = PasswordHash.recommended()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login", auto_error=False)


def get_password_hash(password: str):
    return password_hash.hash(password)


def verify_password(plain_password: str, hashed_password: str):
    return password_hash.verify(plain_password, hashed_password)


def generate_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)


def get_current_user(
    request: Request,
    token: str | None = Depends(oauth2_scheme),
    session: Session = Depends(get_session),
):
    if not token:
        token = request.cookies.get("access_token")

    if not token:
        raise HTTPException(status_code=401, detail="Not authenticated")

    try:
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        parsed_user_id = UUID(user_id)
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Could not validate credentials")
    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid token subject")

    user = session.get(Users, parsed_user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


def RoleChecker(allowed_roles: List[str]):
    def role_checker(
        current_user: Users = Depends(get_current_user),
        session: Session = Depends(get_session),
    ):
        role = session.get(Roles, current_user.role_id)
        if not role or role.name not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to access this resource",
            )
        return current_user

    return role_checker
