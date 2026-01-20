"""
Seed initial data for development.
Creates default store, roles, admin user, and store hours.
This script is idempotent - safe to run multiple times.
"""
import sys
import os
from datetime import datetime, time

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from sqlalchemy.orm import Session
from db.session import SessionLocal
from domain.models.store import Store, StoreHours
from domain.models.user import User, Role
from utils.security import get_password_hash
from config import settings


def seed_data():
    """Seed initial data."""
    db: Session = SessionLocal()
    
    try:
        # Create default store
        store = db.query(Store).filter(Store.name == "My Store").first()
        if not store:
            store = Store(
                name="My Store",
                timezone="America/New_York",
                currency="USD",
                tax_rate=0.00,
                is_open=True,
                default_language="en",
                supported_languages='["en", "fr", "zh"]',
                address="123 Main St",
                phone="+1-555-0123",
                email="store@ministore.local"
            )
            db.add(store)
            db.commit()
            db.refresh(store)
            print(f"Created default store: {store.name} (ID: {store.id})")
        else:
            print(f"Store already exists: {store.name} (ID: {store.id})")
        
        # Create default roles
        roles_data = [
            {"name": "Admin"},
            {"name": "Cashier"},
            {"name": "BackOfHouseStaff"},
        ]
        
        created_roles = {}
        for role_data in roles_data:
            role = db.query(Role).filter(
                Role.store_id == store.id,
                Role.name == role_data["name"]
            ).first()
            
            if not role:
                role = Role(
                    store_id=store.id,
                    name=role_data["name"]
                )
                db.add(role)
                db.commit()
                db.refresh(role)
                print(f"Created role: {role.name} (ID: {role.id})")
            else:
                print(f"Role already exists: {role.name} (ID: {role.id})")
            
            created_roles[role_data["name"]] = role
        
        # Create default admin user
        admin_email = "admin@ministore.local"
        admin_user = db.query(User).filter(
            User.store_id == store.id,
            User.email == admin_email
        ).first()
        
        if not admin_user:
            admin_user = User(
                store_id=store.id,
                email=admin_email,
                display_name="Admin User",
                password_hash=get_password_hash("admin123"),
                status="active"
            )
            db.add(admin_user)
            db.commit()
            db.refresh(admin_user)
            
            # Assign Admin role
            admin_role = created_roles["Admin"]
            admin_user.roles.append(admin_role)
            db.commit()
            
            print(f"Created admin user: {admin_user.email} (ID: {admin_user.id})")
            print("⚠️  Default password: admin123 - CHANGE THIS IMMEDIATELY!")
        else:
            print(f"Admin user already exists: {admin_user.email} (ID: {admin_user.id})")
        
        # Create default store hours
        # Monday-Friday: 9:00-17:00, Saturday: 10:00-16:00, Sunday: closed
        hours_data = [
            {"day": 0, "open": time(9, 0), "close": time(17, 0), "closed": False},  # Monday
            {"day": 1, "open": time(9, 0), "close": time(17, 0), "closed": False},  # Tuesday
            {"day": 2, "open": time(9, 0), "close": time(17, 0), "closed": False},  # Wednesday
            {"day": 3, "open": time(9, 0), "close": time(17, 0), "closed": False},  # Thursday
            {"day": 4, "open": time(9, 0), "close": time(17, 0), "closed": False},  # Friday
            {"day": 5, "open": time(10, 0), "close": time(16, 0), "closed": False},  # Saturday
            {"day": 6, "open": None, "close": None, "closed": True},  # Sunday
        ]
        
        for hour_data in hours_data:
            store_hour = db.query(StoreHours).filter(
                StoreHours.store_id == store.id,
                StoreHours.day_of_week == hour_data["day"]
            ).first()
            
            if not store_hour:
                store_hour = StoreHours(
                    store_id=store.id,
                    day_of_week=hour_data["day"],
                    open_time=hour_data["open"],
                    close_time=hour_data["close"],
                    is_closed=hour_data["closed"]
                )
                db.add(store_hour)
                db.commit()
                print(f"Created store hours for day {hour_data['day']}")
            else:
                print(f"Store hours already exist for day {hour_data['day']}")
        
        print("\n✅ Seed data created successfully!")
        
    except Exception as e:
        db.rollback()
        print(f"\n❌ Error seeding data: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_data()

