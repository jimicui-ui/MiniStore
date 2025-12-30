"""
Helper script to create a test user in the database for API testing.
This script connects directly to the database and creates a user with proper password hash.
"""
import sys
import os

# Add parent directory to path to import modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from config import settings
from domain.models.user import User, Role
from domain.models.store import Store
from utils.security import get_password_hash

def create_test_user():
    """Create a test user in the database."""
    print("Creating test user in database...")
    
    # Create database connection
    engine = create_engine(settings.database_url)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        # Get or create store (assuming store ID 1 exists)
        store = db.query(Store).filter(Store.id == 1).first()
        if not store:
            print("ERROR: Store with ID 1 does not exist!")
            print("Please run the seed data script first.")
            return False
        
        print(f"Found store: {store.name} (ID: {store.id})")
        
        # Get or create Admin role
        admin_role = db.query(Role).filter(
            Role.store_id == store.id,
            Role.name == "Admin"
        ).first()
        
        if not admin_role:
            print("Creating Admin role...")
            admin_role = Role(
                store_id=store.id,
                name="Admin"
            )
            db.add(admin_role)
            db.commit()
            db.refresh(admin_role)
            print(f"Created Admin role (ID: {admin_role.id})")
        else:
            print(f"Found Admin role (ID: {admin_role.id})")
        
        # Check if test user already exists
        test_email = "admin@test.com"
        existing_user = db.query(User).filter(
            User.store_id == store.id,
            User.email == test_email
        ).first()
        
        if existing_user:
            print(f"User {test_email} already exists. Updating password...")
            existing_user.password_hash = get_password_hash("admin123")
            existing_user.status = "active"
            db.commit()
            print(f"Updated user: {test_email} / admin123")
            
            # Ensure user has Admin role
            if admin_role not in existing_user.roles:
                existing_user.roles.append(admin_role)
                db.commit()
                print("Assigned Admin role to user")
        else:
            # Create new test user
            print(f"Creating new user: {test_email}")
            test_user = User(
                store_id=store.id,
                email=test_email,
                display_name="Test Admin",
                password_hash=get_password_hash("admin123"),
                status="active"
            )
            db.add(test_user)
            db.commit()
            db.refresh(test_user)
            
            # Assign Admin role
            test_user.roles.append(admin_role)
            db.commit()
            
            print(f"Created user: {test_email} / admin123")
            print(f"User ID: {test_user.id}")
        
        print("\nTest user credentials:")
        print(f"  Email: {test_email}")
        print(f"  Password: admin123")
        print(f"  Role: Admin")
        print("\nYou can now use these credentials to test the API!")
        
        return True
        
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
        return False
    finally:
        db.close()

if __name__ == "__main__":
    success = create_test_user()
    sys.exit(0 if success else 1)

