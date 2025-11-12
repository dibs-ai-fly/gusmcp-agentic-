#!/usr/bin/env python3
"""
Script untuk reset password admin
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

def reset_admin_password():
    """Reset admin password"""
    from database.connection import get_db
    from database.models import User
    
    print("🔧 Reset Admin Password")
    print("=" * 60)
    
    username = input("Enter username (default: admin): ").strip() or "admin"
    new_password = input("Enter new password: ").strip()
    
    if not new_password:
        print("❌ Password cannot be empty!")
        return
    
    if len(new_password) < 6:
        print("❌ Password must be at least 6 characters!")
        return
    
    try:
        with get_db() as db:
            user = db.query(User).filter(User.username == username).first()
            
            if not user:
                print(f"❌ User '{username}' not found!")
                print("\n📋 Available users:")
                users = db.query(User).all()
                for u in users:
                    print(f"   - {u.username}")
                return
            
            # Set new password
            user.set_password(new_password)
            db.flush()
            
            print(f"\n✅ Password updated successfully!")
            print(f"   Username: {username}")
            print(f"   New Password: {new_password}")
            print(f"\n🔐 You can now login with these credentials.")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

def list_all_users():
    """List all users"""
    from database.connection import get_db
    from database.models import User
    
    print("\n📋 All Users:")
    print("=" * 60)
    
    try:
        with get_db() as db:
            users = db.query(User).all()
            
            if not users:
                print("No users found in database.")
                return
            
            for user in users:
                print(f"\n👤 Username: {user.username}")
                print(f"   Email: {user.email}")
                print(f"   Active: {user.is_active}")
                print(f"   Admin: {user.is_admin}")
                print(f"   ID: {user.id}")
                
    except Exception as e:
        print(f"❌ Error: {e}")

def create_new_user():
    """Create new user"""
    from database.db_utils import create_user
    
    print("\n➕ Create New User")
    print("=" * 60)
    
    username = input("Username: ").strip()
    email = input("Email: ").strip()
    password = input("Password: ").strip()
    is_admin = input("Admin user? (y/n): ").strip().lower() == 'y'
    
    if not username or not email or not password:
        print("❌ All fields are required!")
        return
    
    try:
        user = create_user(
            username=username,
            email=email,
            password=password,
            is_admin=is_admin
        )
        
        print(f"\n✅ User created successfully!")
        print(f"   Username: {user['username']}")
        print(f"   Email: {user['email']}")
        print(f"   Admin: {user.get('is_admin', False)}")
        
    except Exception as e:
        print(f"❌ Error: {e}")

def test_login():
    """Test login credentials"""
    from database.db_utils import authenticate_user
    
    print("\n🔐 Test Login")
    print("=" * 60)
    
    username = input("Username: ").strip()
    password = input("Password: ").strip()
    
    try:
        user = authenticate_user(username, password)
        
        if user:
            print("\n✅ Login successful!")
            print(f"   User ID: {user['id']}")
            print(f"   Username: {user['username']}")
            print(f"   Email: {user['email']}")
            print(f"   Admin: {user.get('is_admin', False)}")
        else:
            print("\n❌ Login failed! Invalid username or password.")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

def main():
    """Main menu"""
    while True:
        print("\n" + "=" * 60)
        print("🔧 XGUS MCP ORCHESTRATOR - USER MANAGEMENT")
        print("=" * 60)
        print("\n1. Reset Admin Password")
        print("2. List All Users")
        print("3. Create New User")
        print("4. Test Login")
        print("5. Exit")
        
        choice = input("\nSelect option (1-5): ").strip()
        
        if choice == "1":
            reset_admin_password()
        elif choice == "2":
            list_all_users()
        elif choice == "3":
            create_new_user()
        elif choice == "4":
            test_login()
        elif choice == "5":
            print("\n👋 Goodbye!")
            break
        else:
            print("❌ Invalid option!")

if __name__ == "__main__":
    main()
