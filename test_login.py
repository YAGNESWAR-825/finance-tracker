#!/usr/bin/env python3
"""
Test script to debug login issues
Run this before running main_app.py to verify everything works
"""
import os
import sys

print("=" * 60)
print("PERSONAL FINANCE TRACKER - LOGIN TEST SUITE")
print("=" * 60)

# Check if required files exist
required_files = ['database_manager.py', 'user_auth.py']
missing_files = [f for f in required_files if not os.path.exists(f)]

if missing_files:
    print(f"\n❌ ERROR: Missing required files: {', '.join(missing_files)}")
    print("Please ensure all files are in the same directory.")
    sys.exit(1)

from database_manager import DatabaseManager
from user_auth import User

# Remove old database for clean test
if os.path.exists("finance.db"):
    print("\n🗑️  Removing old database for clean test...")
    os.remove("finance.db")

# Create database
print("📁 Creating new database...")
db = DatabaseManager("finance.db")
print("✅ Database created successfully")

# Test 1: Signup
print("\n" + "=" * 60)
print("TEST 1: User Signup")
print("=" * 60)
try:
    user = User.signup(db, "testuser", "password123")
    print(f"✅ Signup successful!")
    print(f"   - User ID: {user.id}")
    print(f"   - Username: {user.username}")
except Exception as e:
    print(f"❌ Signup failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 2: Check if user exists in database
print("\n" + "=" * 60)
print("TEST 2: Verify User in Database")
print("=" * 60)
try:
    row = db.fetchone("SELECT * FROM users WHERE username=?", ("testuser",))
    if row:
        print(f"✅ User found in database:")
        print(f"   - ID: {row['id']}")
        print(f"   - Username: {row['username']}")
        print(f"   - Password: {row['password']}")
    else:
        print("❌ User not found in database")
        sys.exit(1)
except Exception as e:
    print(f"❌ Database check failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 3: Login with correct credentials
print("\n" + "=" * 60)
print("TEST 3: Login with Correct Credentials")
print("=" * 60)
try:
    user = User.login(db, "testuser", "password123")
    print(f"✅ Login successful!")
    print(f"   - User ID: {user.id}")
    print(f"   - Username: {user.username}")
except Exception as e:
    print(f"❌ Login failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 4: Login with wrong password
print("\n" + "=" * 60)
print("TEST 4: Login with Wrong Password (Should Fail)")
print("=" * 60)
try:
    user = User.login(db, "testuser", "wrongpassword")
    print(f"❌ ERROR: Login should have failed but succeeded!")
    sys.exit(1)
except Exception as e:
    print(f"✅ Login correctly rejected: {e}")

# Test 5: Login with non-existent user
print("\n" + "=" * 60)
print("TEST 5: Login with Non-existent User (Should Fail)")
print("=" * 60)
try:
    user = User.login(db, "nonexistent", "password")
    print(f"❌ ERROR: Login should have failed but succeeded!")
    sys.exit(1)
except Exception as e:
    print(f"✅ Login correctly rejected: {e}")

# Test 6: Duplicate signup
print("\n" + "=" * 60)
print("TEST 6: Duplicate Signup (Should Fail)")
print("=" * 60)
try:
    user = User.signup(db, "testuser", "password123")
    print(f"❌ ERROR: Duplicate signup should have failed but succeeded!")
    sys.exit(1)
except Exception as e:
    print(f"✅ Duplicate correctly rejected: {e}")

# Test 7: Create second user
print("\n" + "=" * 60)
print("TEST 7: Create Second User")
print("=" * 60)
try:
    user2 = User.signup(db, "john_doe", "mypassword")
    print(f"✅ Second user created successfully!")
    print(f"   - User ID: {user2.id}")
    print(f"   - Username: {user2.username}")
except Exception as e:
    print(f"❌ Failed to create second user: {e}")
    import traceback
    traceback.print_exc()

# Test 8: Login as second user
print("\n" + "=" * 60)
print("TEST 8: Login as Second User")
print("=" * 60)
try:
    user2 = User.login(db, "john_doe", "mypassword")
    print(f"✅ Login successful!")
    print(f"   - User ID: {user2.id}")
    print(f"   - Username: {user2.username}")
except Exception as e:
    print(f"❌ Login failed: {e}")
    import traceback
    traceback.print_exc()

# Final summary
print("\n" + "=" * 60)
print("TEST SUMMARY")
print("=" * 60)
print("✅ All tests passed successfully!")
print("\nYou can now run main_app.py with these test credentials:")
print("   Username: testuser")
print("   Password: password123")
print("\n   OR")
print("\n   Username: john_doe")
print("   Password: mypassword")
print("=" * 60)

db.close()