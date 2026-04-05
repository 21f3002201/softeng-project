import pytest
from uuid import uuid4


def test_notify_payment_success(client, served_order, kitchen_staff):
    """Kitchen staff successfully notifies cashier for payment"""
    response = client.patch(
        f"/orders/{served_order.order_group_id}/notify-payment",
        params={"staff_id": str(kitchen_staff.id)}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Cashier notified for payment"
    assert data["table_no"] == 5


def test_notify_payment_order_not_done(client, test_order, kitchen_staff):
    """Returns 400 if order is not yet served (done)"""
    response = client.patch(
        f"/orders/{test_order.order_group_id}/notify-payment",
        params={"staff_id": str(kitchen_staff.id)}
    )
    assert response.status_code == 400
    assert "must be marked as done" in response.json()["detail"]


def test_notify_payment_invalid_staff(client, served_order):
    """Returns 403 for non-existent or non-kitchen staff"""
    response = client.patch(
        f"/orders/{served_order.order_group_id}/notify-payment",
        params={"staff_id": str(uuid4())}
    )
    assert response.status_code == 403


def test_complete_payment_success(client, served_order, cashier_staff, session):
    """Cashier successfully completes payment"""
    # First notify for payment
    client.patch(
        f"/orders/{served_order.order_group_id}/notify-payment",
        params={"staff_id": str(cashier_staff.id)}  # This will fail, but showing flow
    )
    
    response = client.post(
        f"/orders/{served_order.order_group_id}/complete-payment",
        params={
            "cashier_id": str(cashier_staff.id),
            "payment_method": "cash"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Payment completed successfully"
    assert "bill_id" in data
    assert "total_amount" in data
    assert data["payment_method"] == "cash"


def test_complete_payment_card(client, served_order, cashier_staff):
    """Payment with card method"""
    response = client.post(
        f"/orders/{served_order.order_group_id}/complete-payment",
        params={
            "cashier_id": str(cashier_staff.id),
            "payment_method": "card"
        }
    )
    assert response.status_code == 200
    assert response.json()["payment_method"] == "card"


def test_complete_payment_upi(client, served_order, cashier_staff):
    """Payment with UPI method"""
    response = client.post(
        f"/orders/{served_order.order_group_id}/complete-payment",
        params={
            "cashier_id": str(cashier_staff.id),
            "payment_method": "upi"
        }
    )
    assert response.status_code == 200
    assert response.json()["payment_method"] == "upi"


def test_complete_payment_not_served(client, test_order, cashier_staff):
    """Returns 400 if order not yet served"""
    response = client.post(
        f"/orders/{test_order.order_group_id}/complete-payment",
        params={
            "cashier_id": str(cashier_staff.id),
            "payment_method": "cash"
        }
    )
    assert response.status_code == 400
    assert "must be served" in response.json()["detail"]


def test_complete_payment_already_paid(client, session, served_order, cashier_staff):
    """Returns 400 if order already paid"""
    # First payment
    client.post(
        f"/orders/{served_order.order_group_id}/complete-payment",
        params={
            "cashier_id": str(cashier_staff.id),
            "payment_method": "cash"
        }
    )
    
    # Try to pay again
    response = client.post(
        f"/orders/{served_order.order_group_id}/complete-payment",
        params={
            "cashier_id": str(cashier_staff.id),
            "payment_method": "card"
        }
    )
    assert response.status_code == 400
    assert "already paid" in response.json()["detail"]


def test_complete_payment_invalid_cashier(client, served_order):
    """Returns 403 for non-existent or non-cashier staff"""
    response = client.post(
        f"/orders/{served_order.order_group_id}/complete-payment",
        params={
            "cashier_id": str(uuid4()),
            "payment_method": "cash"
        }
    )
    assert response.status_code == 403


def test_complete_payment_wrong_restaurant(client, served_order, session, cashier_role):
    """Returns 404 if cashier from different restaurant"""
    # Create cashier from different restaurant
    other_cashier = Users(
        id=uuid4(),
        name="Other Cashier",
        ph_no="7777777777",
        email="other@test.com",
        password="hashed",
        address="789 Street",
        city="Delhi",
        state="DL",
        pincode=110001,
        salary=Decimal("18000"),
        hire_date=datetime.now(timezone.utc).date(),
        role_id=cashier_role.id,
        restaurant_id=uuid4(),  # Different restaurant
        status="active",
        blocked=False,
        is_deleted=False,
    )
    session.add(other_cashier)
    session.commit()
    
    response = client.post(
        f"/orders/{served_order.order_group_id}/complete-payment",
        params={
            "cashier_id": str(other_cashier.id),
            "payment_method": "cash"
        }
    )
    assert response.status_code == 404