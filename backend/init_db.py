from sqlmodel import SQLModel, Session, create_engine, select
from models import Roles, Users
from security import get_password_hash
import os

# Build DATABASE_URL from environment or use SQLite default
db_url = os.getenv("DATABASE_URL")
if not db_url:
    db_url = "sqlite:///./dev.db"
DATABASE_URL = db_url

# Create all tables
engine = create_engine(DATABASE_URL, echo=False)
SQLModel.metadata.create_all(engine)

with Session(engine) as session:
    # Create roles if they don't exist
    roles_data = ["admin", "manager", "kitchen_staff", "biller", "customer"]
    for role_name in roles_data:
        existing = session.exec(select(Roles).where(Roles.name == role_name)).first()
        if not existing:
            new_role = Roles(name=role_name)
            session.add(new_role)
    session.commit()
    print("✓ Roles created/updated")
    
    # Get role IDs
    admin_role = session.exec(select(Roles).where(Roles.name == "admin")).first()
    manager_role = session.exec(select(Roles).where(Roles.name == "manager")).first()
    kitchen_role = session.exec(select(Roles).where(Roles.name == "kitchen_staff")).first()
    biller_role = session.exec(select(Roles).where(Roles.name == "biller")).first()
    
    # Seed test users
    test_users = [
        {
            "email": "admin@restroops.com",
            "password": "admin123",
            "role_id": admin_role.id,
            "name": "Admin User",
            "ph_no": "9999999999",
            "address": "123 Admin St",
            "city": "Admin City",
            "state": "Admin State",
            "pincode": 123456,
        },
        {
            "email": "manager@restroops.com",
            "password": "admin123",
            "role_id": manager_role.id,
            "name": "Manager User",
            "ph_no": "9999999998",
            "address": "456 Manager Ave",
            "city": "Manager City",
            "state": "Manager State",
            "pincode": 654321,
        },
        {
            "email": "kitchen@restroops.com",
            "password": "kitchen123",
            "role_id": kitchen_role.id,
            "name": "Kitchen Staff",
            "ph_no": "9999999997",
            "address": "789 Kitchen Rd",
            "city": "Kitchen City",
            "state": "Kitchen State",
            "pincode": 111111,
        },
        {
            "email": "biller@restroops.com",
            "password": "biller123",
            "role_id": biller_role.id,
            "name": "Billing Staff",
            "ph_no": "9999999996",
            "address": "321 Billing Ln",
            "city": "Billing City",
            "state": "Billing State",
            "pincode": 222222,
        },
    ]
    
    for user_data in test_users:
        email = user_data.pop("email")
        password = user_data.pop("password")
        existing = session.exec(select(Users).where(Users.email == email)).first()
        if not existing:
            new_user = Users(
                email=email,
                password=get_password_hash(password),
                **user_data
            )
            session.add(new_user)
            session.commit()
            print(f"✓ Created user: {email}")
        else:
            print(f"✓ User already exists: {email}")

print("\n✓ Database initialized successfully!")
print("\nTest Credentials:")
print("  Admin:   admin@restroops.com / admin123")
print("  Manager: manager@restroops.com / admin123")
print("  Kitchen: kitchen@restroops.com / kitchen123")
print("  Biller:  biller@restroops.com / biller123")
