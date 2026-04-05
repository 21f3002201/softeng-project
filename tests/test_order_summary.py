import pytest
from uuid import uuid4


def test_get_order_summary_success(client, test_order, test_menu_item):
    """Returns full order summary for valid order_group_id"""
    response = client.get(
        "/orders/summary",
        params={"order_group_id": str(test_order.order_group_id)}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["order_group_id"] == str(test_order.order_group_id)
    assert len(data["items"]) == 1
    assert data["items"][0]["name"] == "Paneer Tikka"
    assert data["items"][0]["quantity"] == 2
    assert data["total"] == 289.0 * 2


def test_get_order_summary_not_found(client):
    """Returns 404 for non-existent order_group_id"""
    response = client.get(
        "/orders/summary",
        params={"order_group_id": str(uuid4())}
    )
    assert response.status_code == 404


def test_get_order_summary_raw_status(client, test_order):
    """Returns raw_status field for frontend cancel button logic"""
    response = client.get(
        "/orders/summary",
        params={"order_group_id": str(test_order.order_group_id)}
    )
    assert response.status_code == 200
    assert response.json()["raw_status"] == "pending"