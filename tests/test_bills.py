import pytest
from uuid import uuid4
from decimal import Decimal
from models import Bills


# ─────────────────────────────────────────────
# Fixture: Create Bill
# ─────────────────────────────────────────────
@pytest.fixture(name="test_bill")
def test_bill_fixture(session, test_order):
    bill = Bills(
        id=uuid4(),
        order_group_id=test_order.order_group_id,
        total_amount=Decimal("578.00"),
        tax_amount=Decimal("28.90"),
        discount_amount=Decimal("0.00"),
        final_amount=Decimal("606.90"),
        payment_method="cash",
        payment_status=False,
    )
    session.add(bill)
    session.commit()
    session.refresh(bill)
    return bill


# ─────────────────────────────────────────────
# TEST: Get Pending Bills
# ─────────────────────────────────────────────
def test_get_pending_bills_success(client, test_bill, cashier_staff):
    response = client.get(
        "/bills/pending",
        params={"staff_id": str(cashier_staff.id)}
    )

    assert response.status_code == 200
    data = response.json()

    assert "pending_bills" in data
    assert len(data["pending_bills"]) == 1
    assert data["pending_bills"][0]["order_group_id"] == str(test_bill.order_group_id)


def test_get_pending_bills_unauthorized(client):
    response = client.get(
        "/bills/pending",
        params={"staff_id": str(uuid4())}
    )

    assert response.status_code == 403


# ─────────────────────────────────────────────
# TEST: Complete Payment
# ─────────────────────────────────────────────
def test_complete_payment_success(client, test_bill, cashier_staff):
    response = client.patch(
        f"/bills/{test_bill.id}/pay",
        params={
            "staff_id": str(cashier_staff.id),
            "payment_method": "upi"
        }
    )

    assert response.status_code == 200
    data = response.json()

    assert data["payment_status"] is True
    assert data["payment_method"] == "upi"


def test_complete_payment_with_discount(client, test_bill, cashier_staff):
    response = client.patch(
        f"/bills/{test_bill.id}/pay",
        params={
            "staff_id": str(cashier_staff.id),
            "payment_method": "cash",
            "discount_amount": "50"
        }
    )

    assert response.status_code == 200
    data = response.json()

    assert float(data["final_amount"]) == 606.90 - 50


def test_complete_payment_already_paid(client, session, test_bill, cashier_staff):
    # Mark as already paid
    test_bill.payment_status = True
    session.add(test_bill)
    session.commit()

    response = client.patch(
        f"/bills/{test_bill.id}/pay",
        params={
            "staff_id": str(cashier_staff.id),
            "payment_method": "cash"
        }
    )

    assert response.status_code == 400


def test_complete_payment_discount_exceeds_total(client, test_bill, cashier_staff):
    response = client.patch(
        f"/bills/{test_bill.id}/pay",
        params={
            "staff_id": str(cashier_staff.id),
            "payment_method": "cash",
            "discount_amount": "9999"
        }
    )

    assert response.status_code == 400