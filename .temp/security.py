"""
This file handles
- password hashing (argon2)
- signing
- verification

{
  "sub": "user_123",
  "roles": ["admin", "editor"],
  "exp": 1710003600
}
"""

from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash

from config import config

ACCESS_TOKEN_EXPIRE_MINUTES = config.get("ACCESS_TOKEN_EXPIRE_MINUTES")
JWT_SECRET_KEY = config.get("SECRET_KEY")
JWT_ALGORITHM = config.get("JWT_ALGORITHM")
password_hash = PasswordHash.recommended()


def get_password_hash(password):
    return password_hash.hash(password)


def verify_password(plain_password, hashed_password):
    return password_hash.verify(plain_password, hashed_password)


def jwt_encode():
    # done in generate_access_token
    pass


def jwt_decode(encoded_jwt: str):
    payload = jwt.decode(encoded_jwt, JWT_SECRET_KEY, algorithms=JWT_ALGORITHM)
    return payload


def generate_access_token(data: dict, expiry_duration_min: float):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=expiry_duration_min)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)
    return encoded_jwt


def get_current_user(encoded_jwt: str):
    payload = jwt_decode(encoded_jwt)
    user_id = payload.get("sub")
    roles = payload.get("roles")
    return {"user_id": user_id, "roles": roles}


def authenticate_user(user_id: int, password: str):
    from routes.user import get_user

    user = get_user(user_id)
    hashed_password = get_password_hash(password)
    if not user:
        return False
    if not verify_password(password, hashed_password):
        return False
    return user
