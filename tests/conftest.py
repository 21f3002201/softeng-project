import os

os.environ["DATABASE_URL"] = "sqlite://"
os.environ["JWT_SECRET_KEY"] = "test_secret"

import sys

import pytest
from fastapi.testclient import TestClient
from sqlmodel import SQLModel, Session, create_engine
from sqlmodel.pool import StaticPool

# Monkey-patch SQLite to handle JSONB as JSON
import sqlalchemy.dialects.sqlite.base as sqlite_base

def visit_JSONB(self, type_, **kw):
    return self.visit_JSON(type_, **kw)

sqlite_base.SQLiteTypeCompiler.visit_JSONB = visit_JSONB

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from main import app
from database import get_session
from models import (
    Menu, Orders, Users, Roles
)
from uuid import uuid4
from datetime import datetime, timezone
from decimal import Decimal

# ── In-memory SQLite DB for tests ──────────────────────────────
@pytest.fixture(name="session")
def session_fixture():
    engine = create_engine(
        "sqlite://",  # in-memory
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    SQLModel.metadata.drop_all(engine)

# ... rest of your conftest.py

@pytest.fixture(name="client")
def client_fixture(session: Session):
    def get_session_override():
        yield session

    app.dependency_overrides[get_session] = get_session_override
    client = TestClient(app)
    yield client
    app.dependency_overrides.clear()


# ── Shared test data fixtures ──────────────────────────────────

@pytest.fixture(name="restaurant_id")
def restaurant_id_fixture():
    return uuid4()


@pytest.fixture(name="test_menu_item")
def test_menu_item_fixture(session: Session, restaurant_id):
    item = Menu(
        id=uuid4(),
        restaurant_id=restaurant_id,
        name="Paneer Tikka",
        description="Grilled paneer",
        price=289.0,
        is_available=True,
        image_base64="",
        is_deleted=False,
    )
    session.add(item)
    session.commit()
    session.refresh(item)
    return item


@pytest.fixture(name="kitchen_role")
def kitchen_role_fixture(session: Session):
    role = Roles(id=uuid4(), name="kitchen_staff")
    session.add(role)
    session.commit()
    session.refresh(role)
    return role


@pytest.fixture(name="kitchen_staff")
def kitchen_staff_fixture(session: Session, kitchen_role, restaurant_id):
    staff = Users(
        id=uuid4(),
        name="Kitchen Staff",
        ph_no="9999999999",
        email="kitchen@test.com",
        password="hashed",
        address="123 Street",
        city="Mumbai",
        state="MH",
        pincode=400001,
        salary=Decimal("20000"),
        hire_date=datetime.now(timezone.utc).date(),
        role_id=kitchen_role.id,
        restaurant_id=restaurant_id,
        status="active",
        blocked=False,
        is_deleted=False,
    )
    session.add(staff)
    session.commit()
    session.refresh(staff)
    return staff


@pytest.fixture(name="test_order")
def test_order_fixture(session: Session, test_menu_item, restaurant_id):
    order_group_id = uuid4()
    order = Orders(
        id=uuid4(),
        order_group_id=order_group_id,
        menu_id=test_menu_item.id,
        quantity=2,
        customer_ph_no="9876543210",
        restaurant_id=restaurant_id,
        table_no=5,
        status="pending",
        created_at=datetime.now(timezone.utc),
    )
    session.add(order)
    session.commit()
    session.refresh(order)
    return order


@pytest.fixture(name="test_inventory")
def test_inventory_fixture(session: Session, restaurant_id, kitchen_staff):
    item = Inventory(
        id=uuid4(),
        restaurant_id=restaurant_id,
        item_name="Tomatoes",
        quantity=100,
        unit="kg",
        reorder_level=20,
    )
    session.add(item)
    session.commit()
    session.refresh(item)
    return item

@pytest.fixture(name="cashier_role")
def cashier_role_fixture(session: Session):
    role = Roles(id=uuid4(), name="cashier")
    session.add(role)
    session.commit()
    session.refresh(role)
    return role


@pytest.fixture(name="cashier_staff")
def cashier_staff_fixture(session: Session, cashier_role, restaurant_id):
    staff = Users(
        id=uuid4(),
        name="Cashier Staff",
        ph_no="8888888888",
        email="cashier@test.com",
        password="hashed",
        address="456 Street",
        city="Mumbai",
        state="MH",
        pincode=400001,
        salary=Decimal("18000"),
        hire_date=datetime.now(timezone.utc).date(),
        role_id=cashier_role.id,
        restaurant_id=restaurant_id,
        status="active",
        blocked=False,
        is_deleted=False,
    )
    session.add(staff)
    session.commit()
    session.refresh(staff)
    return staff


@pytest.fixture(name="served_order")
def served_order_fixture(session: Session, test_menu_item, restaurant_id):
    """Order that's already marked as done (served)"""
    order_group_id = uuid4()
    order = Orders(
        id=uuid4(),
        order_group_id=order_group_id,
        menu_id=test_menu_item.id,
        quantity=2,
        customer_ph_no="9876543210",
        restaurant_id=restaurant_id,
        table_no=5,
        status="done",  # Already served
        created_at=datetime.now(timezone.utc),
    )
    session.add(order)
    session.commit()
    session.refresh(order)
    return order