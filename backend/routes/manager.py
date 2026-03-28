from datetime import date, datetime
from decimal import Decimal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict
from sqlmodel import Session, select

from database import get_session
from models import Users
from security import RoleChecker, get_password_hash

router = APIRouter()


class UserCreate(BaseModel):
    name: str
    ph_no: str
    email: str
    password: str
    blocked: bool = False
    address: str
    city: str
    state: str
    pincode: int
    salary: Decimal | None = None
    hire_date: date | None = None
    status: str | None = "active"
    restaurant_id: UUID | None = None
    role_id: UUID | None = None


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    ph_no: str
    email: str
    blocked: bool
    address: str
    city: str
    state: str
    pincode: int
    created_at: datetime | None = None
    is_deleted: bool | None = None
    salary: Decimal | None = None
    hire_date: date | None = None
    status: str | None = None
    restaurant_id: UUID | None = None
    role_id: UUID | None = None


@router.post(
    "/users/create",
    response_model=UserRead,
    dependencies=[Depends(RoleChecker(["manager"]))],
)
def create_user(
    payload: UserCreate,
    session: Session = Depends(get_session),
):
    existing_email = session.exec(select(Users).where(Users.email == payload.email)).first()
    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email already exists",
        )

    existing_name = session.exec(select(Users).where(Users.name == payload.name)).first()
    if existing_name:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this name already exists",
        )

    user = Users(
        name=payload.name,
        ph_no=payload.ph_no,
        email=payload.email,
        password=get_password_hash(payload.password),
        blocked=payload.blocked,
        address=payload.address,
        city=payload.city,
        state=payload.state,
        pincode=payload.pincode,
        salary=payload.salary,
        hire_date=payload.hire_date,
        status=payload.status,
        restaurant_id=payload.restaurant_id,
        role_id=payload.role_id,
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user
