import pytest
from uuid import uuid4


def test_place_order_success(client, test_menu_item, restaurant_id):
    """Successfully places an order"""
    response = client.post("/orders", json={
        "restaurant_id": str(restaurant_id),
        "customer_ph": "9876543210",
        "orders": [
            {"menu_id": str(test_menu_item.id), "quantity": 2}
        ]
    })
    assert response.status_code == 201
    data = response.json()
    assert "order_group_id" in data
    assert data["message"] == "Order placed successfully with 1 item(s)"  


def test_place_order_multiple_items(client, test_menu_item, session, restaurant_id):
    """Places order with multiple items — same order_group_id"""
    from models import Menu
    item2 = Menu(
        id=uuid4(), restaurant_id=restaurant_id,
        name="Veg Biryani", description="Rice dish",
        price=319.0, is_available=True, image_base64="", is_deleted=False
    )
    session.add(item2)
    session.commit()

    response = client.post("/orders", json={
        "restaurant_id": str(restaurant_id),
        "customer_ph": "9876543210",
        "orders": [
            {"menu_id": str(test_menu_item.id), "quantity": 1},
            {"menu_id": str(item2.id), "quantity": 2},
        ]
    })
    assert response.status_code == 201
    data = response.json()
    assert len(data["orders"]) == 2
    # Both items share same order_group_id
    group_ids = {o["order_group_id"] for o in data["orders"]}
    assert len(group_ids) == 1


def test_place_order_invalid_menu_item(client, restaurant_id):
    """Returns 404 for non-existent menu item"""
    response = client.post("/orders", json={
        "restaurant_id": str(restaurant_id),
        "customer_ph": "9876543210",
        "orders": [{"menu_id": str(uuid4()), "quantity": 1}]
    })
    assert response.status_code == 404


def test_cancel_order_success(client, test_order):
    """Successfully cancels a pending order"""
    response = client.patch(
        f"/orders/{test_order.order_group_id}/cancel",
        params={"customer_ph": "9876543210"}
    )
    assert response.status_code == 200
    assert response.json()["message"] == "Order cancelled successfully"


def test_cancel_order_wrong_phone(client, test_order):
    """Returns 404 if phone number doesn't match"""
    response = client.patch(
        f"/orders/{test_order.order_group_id}/cancel",
        params={"customer_ph": "0000000000"}
    )
    assert response.status_code == 404


def test_cancel_already_done_order(client, session, test_order):
    """Returns 400 if order is already done"""
    test_order.status = "done"
    session.add(test_order)
    session.commit()

    response = client.patch(
        f"/orders/{test_order.order_group_id}/cancel",
        params={"customer_ph": "9876543210"}
    )
    assert response.status_code == 400


def test_cancel_already_cancelled_order(client, session, test_order):
    """Returns 400 if order is already cancelled"""
    test_order.status = "cancelled"
    session.add(test_order)
    session.commit()

    response = client.patch(
        f"/orders/{test_order.order_group_id}/cancel",
        params={"customer_ph": "9876543210"}
    )
    assert response.status_code == 400


def test_mark_order_done_success(client, test_order, kitchen_staff, session):
    """Kitchen staff successfully marks order as done"""
    
    # Add debug output
    print(f"\n=== DEBUG INFO ===")
    print(f"Order restaurant_id: {test_order.restaurant_id}")
    print(f"Staff restaurant_id: {kitchen_staff.restaurant_id}")
    print(f"Staff role_id: {kitchen_staff.role_id}")
    
    # Check if role exists
    from models import Roles
    role = session.get(Roles, kitchen_staff.role_id)
    print(f"Role exists: {role is not None}")
    if role:
        print(f"Role name: {role.name}")
    
    response = client.patch(
        f"/orders/{test_order.order_group_id}/done",
        params={"staff_id": str(kitchen_staff.id)}
    )
    
    print(f"Response status: {response.status_code}")
    print(f"Response body: {response.json()}")
    print(f"=================\n")
    assert response.status_code == 200
    assert response.json()["message"] == "Order marked as done successfully"


def test_mark_order_done_invalid_staff(client, test_order):
    """Returns 403 for non-existent staff"""
    response = client.patch(
        f"/orders/{test_order.order_group_id}/done",
        params={"staff_id": str(uuid4())}
    )
    assert response.status_code == 403


def test_mark_order_done_already_done(client, session, test_order, kitchen_staff):
    """Returns 400 if order is already done"""
    test_order.status = "done"
    session.add(test_order)
    session.commit()

    response = client.patch(
        f"/orders/{test_order.order_group_id}/done",
        params={"staff_id": str(kitchen_staff.id)}
    )
    assert response.status_code == 400