from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session, select

from database import get_session
from models import Roles, Users
from security import generate_access_token, verify_password

router = APIRouter()


@router.post("/login")
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    session: Session = Depends(get_session),
):
    # Find user by email (using username field from OAuth2 form)
    statement = select(Users).where(Users.email == form_data.username)
    user = session.exec(statement).first()

    if not user or not verify_password(form_data.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Get role name for the token
    role = session.get(Roles, user.role_id)
    role_name = role.name if role else "user"

    access_token = generate_access_token(data={"sub": str(user.id), "role": role_name})
    return {"access_token": access_token, "token_type": "bearer"}
