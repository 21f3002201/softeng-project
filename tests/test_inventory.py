import pytest
from uuid import uuid4


def test_add_stock_success(client, test_inventory, kitchen_staff):
    """Successfully adds stock"""
    response = client.patch(
        f"/inventory/{test_inventory.id}",
        json={"action": "add", "quantity": 50},
        params={"staff_id": str(kitchen_staff.id)}
    )
    assert response.status_code == 200
    assert response.json()["updated_quantity"] == 150  # 100 + 50


def test_consume_stock_success(client, test_inventory, kitchen_staff):
    """Successfully consumes stock"""
    response = client.patch(
        f"/inventory/{test_inventory.id}",
        json={"action": "consume", "quantity": 30},
        params={"staff_id": str(kitchen_staff.id)}
    )
    assert response.status_code == 200
    assert response.json()["updated_quantity"] == 70  # 100 - 30


def test_consume_stock_insufficient(client, test_inventory, kitchen_staff):
    """Returns 400 when consuming more than available"""
    response = client.patch(
        f"/inventory/{test_inventory.id}",
        json={"action": "consume", "quantity": 200},
        params={"staff_id": str(kitchen_staff.id)}
    )
    assert response.status_code == 400


def test_update_reorder_level(client, test_inventory, kitchen_staff):
    """Successfully updates reorder level"""
    response = client.patch(
        f"/inventory/{test_inventory.id}",
        json={"action": "reorder_level", "reorder_level": 30},
        params={"staff_id": str(kitchen_staff.id)}
    )
    assert response.status_code == 200
    assert response.json()["updated_quantity"] == 100  # quantity unchanged


def test_low_stock_warning(client, session, test_inventory, kitchen_staff):
    """Returns low_stock_warning=True when stock falls below reorder level"""
    test_inventory.quantity = 25
    test_inventory.reorder_level = 30
    session.add(test_inventory)
    session.commit()

    response = client.patch(
        f"/inventory/{test_inventory.id}",
        json={"action": "consume", "quantity": 10},
        params={"staff_id": str(kitchen_staff.id)}
    )
    assert response.status_code == 200
    assert response.json()["low_stock_warning"] is True


def test_invalid_action(client, test_inventory, kitchen_staff):
    """Returns 400 for unknown action"""
    response = client.patch(
        f"/inventory/{test_inventory.id}",
        json={"action": "delete"},
        params={"staff_id": str(kitchen_staff.id)}
    )
    assert response.status_code == 400


def test_unauthorized_staff(client, test_inventory):
    """Returns 403 for unknown staff"""
    response = client.patch(
        f"/inventory/{test_inventory.id}",
        json={"action": "add", "quantity": 10},
        params={"staff_id": str(uuid4())}
    )
    assert response.status_code == 403