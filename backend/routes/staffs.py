from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from database import get_session
from models import Staffs

router = APIRouter()


# CREATE
@router.post("/staffs", response_model=Staffs)
def create_staff(staff: Staffs, session: Session = Depends(get_session)):
    session.add(staff)
    session.commit()
    session.refresh(staff)
    return staff


# READ (All)
@router.get("/staffs", response_model=List[Staffs])
def get_staffs(session: Session = Depends(get_session)):
    staff= session.exec(select(Staffs)).all()
    return staff


# READ (Single)
@router.get("/staffs/{staff_id}", response_model=Staffs)
def get_staff(staff_id: int, session: Session = Depends(get_session)):
    staff = session.get(Staffs, staff_id)
    if not staff:
        raise HTTPException(status_code=404, detail="Staff not found")
    return staff


# UPDATE
@router.patch("/staffs/{staff_id}", response_model=Staffs)
def update_staff(
    staff_id: int,
    staff_data: Staffs,
    session: Session = Depends(get_session),
):
    db_staff = session.get(Staffs, staff_id)
    if not db_staff:
        raise HTTPException(status_code=404, detail="Staff not found")

    # Excludeunset ensures only provided fields are updated
    data = staff_data.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(db_staff, key, value)

    session.add(db_staff)
    session.commit()
    session.refresh(db_staff)
    return db_staff


# DELETE
@router.delete("/staffs/{staff_id}")
def delete_staff(staff_id: int, session: Session = Depends(get_session)):
    staff = session.get(Staffs, staff_id)
    if not staff:
        raise HTTPException(status_code=404, detail="Staff not found")

    session.delete(staff)
    session.commit()
    return {"ok": True}
