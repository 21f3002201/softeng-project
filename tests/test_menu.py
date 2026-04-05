import pytest
from uuid import uuid4


def test_get_menu_success(client, test_menu_item, restaurant_id):
    """Returns menu items for valid restaurant_id"""
    response = client.get(f"/menu?restaurant_id={restaurant_id}")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["name"] == "Paneer Tikka"


def test_get_menu_not_found(client):
    """Returns 404 for restaurant with no menu items"""
    response = client.get(f"/menu?restaurant_id={uuid4()}")
    assert response.status_code == 404


def test_get_menu_missing_restaurant_id(client):
    """Returns 422 when restaurant_id is missing"""
    response = client.get("/menu")
    assert response.status_code == 422


def test_get_menu_unavailable_filtered(client, session, test_menu_item, restaurant_id):
    """available_only=True should exclude unavailable items"""
    test_menu_item.is_available = False
    session.add(test_menu_item)
    session.commit()

    response = client.get(f"/menu?restaurant_id={restaurant_id}&available_only=true")
    assert response.status_code == 404


def test_get_menu_include_unavailable(client, session, test_menu_item, restaurant_id):
    """available_only=False should include unavailable items"""
    test_menu_item.is_available = False
    session.add(test_menu_item)
    session.commit()

    response = client.get(f"/menu?restaurant_id={restaurant_id}&available_only=false")
    assert response.status_code == 200


def test_get_menu_item_success(client, test_menu_item, restaurant_id):
    """Returns single menu item by id"""
    response = client.get(f"/menu/{test_menu_item.id}?restaurant_id={restaurant_id}")
    assert response.status_code == 200
    assert response.json()["name"] == "Paneer Tikka"


def test_get_menu_item_wrong_restaurant(client, test_menu_item):
    """Returns 404 if item doesn't belong to restaurant"""
    response = client.get(f"/menu/{test_menu_item.id}?restaurant_id={uuid4()}")
    assert response.status_code == 404


def test_get_menu_item_not_found(client, restaurant_id):
    """Returns 404 for non-existent item"""
    response = client.get(f"/menu/{uuid4()}?restaurant_id={restaurant_id}")
    assert response.status_code == 404