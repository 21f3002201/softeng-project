from datetime import date, datetime
from decimal import Decimal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict
from sqlmodel import Session, select

from database import get_session
from models import Roles, Users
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


class UserUpdate(BaseModel):
    ph_no: str | None = None
    blocked: bool | None = None
    address: str | None = None
    city: str | None = None
    state: str | None = None
    pincode: int | None = None
    salary: Decimal | None = None
    hire_date: date | None = None
    status: str | None = None
    restaurant_id: UUID | None = None
    role_id: UUID | None = None


class RoleRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str


def _ensure_existing_role(session: Session, role_id: UUID | None) -> None:
    if role_id is None:
        return
    role = session.get(Roles, role_id)
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Role not found",
        )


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

    _ensure_existing_role(session, payload.role_id)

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


@router.get(
    "/manager/roles",
    response_model=list[RoleRead],
    dependencies=[Depends(RoleChecker(["manager"]))],
)
def list_roles(session: Session = Depends(get_session)):
    roles = session.exec(select(Roles)).all()
    return roles


@router.get(
    "/manager/users",
    response_model=list[UserRead],
    dependencies=[Depends(RoleChecker(["manager"]))],
)
def list_users(
    include_deleted: bool = False,
    session: Session = Depends(get_session),
):
    statement = select(Users)
    if not include_deleted:
        statement = statement.where((Users.is_deleted == False) | (Users.is_deleted.is_(None)))
    users = session.exec(statement).all()
    return users


@router.patch(
    "/manager/users/{user_id}",
    response_model=UserRead,
    dependencies=[Depends(RoleChecker(["manager"]))],
)
def update_user(
    user_id: UUID,
    payload: UserUpdate,
    session: Session = Depends(get_session),
):
    user = session.get(Users, user_id)
    if not user or user.is_deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    _ensure_existing_role(session, payload.role_id)

    updates = payload.model_dump(exclude_unset=True)
    for key, value in updates.items():
        setattr(user, key, value)

    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@router.patch(
    "/manager/users/{user_id}/block",
    response_model=UserRead,
    dependencies=[Depends(RoleChecker(["manager"]))],
)
def block_user(
    user_id: UUID,
    blocked: bool,
    session: Session = Depends(get_session),
):
    user = session.get(Users, user_id)
    if not user or user.is_deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    user.blocked = blocked
    user.status = "blocked" if blocked else (user.status or "active")
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@router.delete(
    "/manager/users/{user_id}",
    response_model=dict,
    dependencies=[Depends(RoleChecker(["manager"]))],
)
def soft_delete_user(
    user_id: UUID,
    session: Session = Depends(get_session),
):
    user = session.get(Users, user_id)
    if not user or user.is_deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    user.is_deleted = True
    user.status = "deleted"
    session.add(user)
    session.commit()

    return {"message": "User deleted", "user_id": str(user.id)}
