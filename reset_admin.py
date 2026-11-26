# reset_admin.py
"""
Find the existing admin user and reset their password to 'mourischoler2026'.
Run:  python reset_admin.py
"""

import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mourischolar.settings')
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()

NEW_PASSWORD = "mourischoler2026"

# Find any superuser or staff account
admins = User.objects.filter(is_superuser=True) | User.objects.filter(is_staff=True)
admins = admins.distinct()

if not admins.exists():
    print("❌ No admin user found. Create one first.")
    sys.exit(1)

print(f"\nFound {admins.count()} admin account(s):\n")
for u in admins:
    print(f"   • username: {u.username}")
    print(f"     email   : {u.email}")
    print(f"     phone   : {u.phone_number}")
    print(f"     staff   : {u.is_staff} | superuser: {u.is_superuser}")
    print()

# Reset ALL of them (so whichever one you remember the username for works)
for u in admins:
    u.set_password(NEW_PASSWORD)
    u.is_staff = True
    u.is_superuser = True
    u.is_active = True
    u.save()
    print(f"✅ Password reset for: {u.username}")

print(f"\n🎉 Done. Login with any of the usernames above and password: {NEW_PASSWORD}\n")