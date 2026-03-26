from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from database import get_session
from models import Users
from security import RoleChecker, get_current_user

router = APIRouter()

biller_only = RoleChecker(["biller"])


@router.get("/billing")
def get_billing_display(
    session: Session = Depends(get_session),
    current_user: Users = Depends(get_current_user),
    _: Users = Depends(biller_only),
):
    """Billing staff dashboard - only accessible by billing staff"""
    return {
        "message": "Welcome to Billing System",
        "user_id": str(current_user.id),
        "email": current_user.email,
        "name": current_user.name,
    }


@router.get("/billing/invoices")
def get_invoices(
    session: Session = Depends(get_session),
    current_user: Users = Depends(get_current_user),
    _: Users = Depends(biller_only),
):
    """Get all invoices for billing"""
    # Placeholder - will be connected to actual invoices table
    return {
        "invoices": [],
        "message": "No invoices found",
    }


@router.post("/billing/invoices/{invoice_id}/process")
def process_invoice(
    invoice_id: str,
    session: Session = Depends(get_session),
    current_user: Users = Depends(get_current_user),
    _: Users = Depends(biller_only),
):
    """Process an invoice for payment"""
    # Placeholder - will be connected to actual invoices table
    return {
        "status": "Invoice processed",
        "invoice_id": invoice_id,
    }


@router.get("/billing/accountsreceivable")
def get_accounts_receivable(
    session: Session = Depends(get_session),
    current_user: Users = Depends(get_current_user),
    _: Users = Depends(biller_only),
):
    """Get accounts receivable summary"""
    # Placeholder
    return {
        "total_receivable": 0,
        "pending_payments": 0,
    }
