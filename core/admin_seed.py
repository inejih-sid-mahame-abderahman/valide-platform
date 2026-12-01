# create_admin.py
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'valide.settings')
django.setup()

from core.models import User


def create_admin():
    phone = '31708835'
    password = 'valide2026'

    if User.objects.filter(phone_number=phone).exists():
        print(f"✅ User with phone {phone} already exists!")
        user = User.objects.get(phone_number=phone)
        print(f"Username: {user.username}, Role: {user.role}")
        return

    user = User.objects.create_user(
        username=phone,
        phone_number=phone,
        password=password,
        first_name='Admin',
        last_name='Valide',
        role='admin',
        is_staff=True,
        is_superuser=True,
        is_active=True,
    )
    user.save()
    print(f"✅ Admin user created successfully!")
    print(f"   Phone: {phone}")
    print(f"   Password: {password}")


if __name__ == '__main__':
    create_admin()