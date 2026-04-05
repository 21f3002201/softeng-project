from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from uuid import UUID
from typing import Optional
from models import Bills, Users
from database import get_session   # ✅ FIXED

router = APIRouter(prefix="/bills", tags=["Bills"])


# ✅ GET /bills/pending
@router.get("/pending")
def get_pending_bills(staff_id: UUID, session: Session = Depends(get_session)):

    staff = session.get(Users, staff_id)
    if not staff:
        raise HTTPException(status_code=403, detail="Unauthorized")

    bills = session.exec(
        select(Bills).where(Bills.payment_status == False)
    ).all()

    return {
        "pending_bills": bills
    }


# ✅ PATCH /bills/{id}/pay
@router.patch("/{bill_id}/pay")
def complete_payment(
    bill_id: UUID,
    staff_id: UUID,
    payment_method: str,
    discount_amount: Optional[float] = 0,
    session: Session = Depends(get_session)
):

    staff = session.get(Users, staff_id)
    if not staff:
        raise HTTPException(status_code=403, detail="Unauthorized")

    bill = session.get(Bills, bill_id)
    if not bill:
        raise HTTPException(status_code=404, detail="Bill not found")

    if bill.payment_status:
        raise HTTPException(status_code=400, detail="Already paid")

    if discount_amount and discount_amount > bill.final_amount:
        raise HTTPException(status_code=400, detail="Invalid discount")

    if discount_amount:
        bill.discount_amount = discount_amount
        bill.final_amount -= discount_amount

    bill.payment_method = payment_method
    bill.payment_status = True

    session.add(bill)
    session.commit()
    session.refresh(bill)

    return bill