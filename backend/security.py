from datetime import datetime, timedelta, timezone
from typing import Optional
from jose import JWTError, jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, VerificationError, InvalidHashError
import os

SECRET_KEY = os.getenv("SECRET_KEY", "change-me-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 8  # 8 hours

# Use argon2-cffi directly — avoids passlib compatibility issues with argon2id hashes
_ph = PasswordHasher(
    time_cost=3,
    memory_cost=65536,
    parallelism=4,
)


def verify_password(plain: str, hashed: str) -> bool:
    # Plain text fallback for dev accounts (plain passwords with no $ prefix)
    if not hashed.startswith("$"):
        return plain == hashed

    try:
        return _ph.verify(hashed, plain)
    except VerifyMismatchError:
        # Password is wrong — normal case
        return False
    except (VerificationError, InvalidHashError) as e:
        # Hash format issue — log and return False
        print(f"[security] verify_password hash error: {e} | hash prefix: {hashed[:30]}")
        return False
    except Exception as e:
        print(f"[security] verify_password unexpected error: {e}")
        return False


def hash_password(plain: str) -> str:
    return _ph.hash(plain)


# Alias used by manager.py
get_password_hash = hash_password


def generate_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def decode_access_token(token: str) -> Optional[dict]:
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError:
        return None