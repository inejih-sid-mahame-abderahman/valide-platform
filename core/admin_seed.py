# core/management/commands/admin_seed.py
# OR just place as: core/admin_seed.py
#
# Usage:
#   python manage.py admin_seed
#   OR: python core/admin_seed.py (if using standalone mode)

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.db import transaction


PHONE_NUMBER = "31708835"
PASSWORD = "valide2026"

# Adjust these to match your actual Admin model fields
ADMIN_DEFAULTS = {
    "username": "admin",
    "phone_number": PHONE_NUMBER,
    "first_name": "Admin",
    "last_name": "Valide",
    "email": "admin@valide.app",
    "is_active": True,
    "is_staff": True,
    "is_superuser": True,
    "role": "admin",  # if your model has a role field
}


class Command(BaseCommand):
    help = "Seed (create or update) the Valide admin account."

    def handle(self, *args, **options):
        User = get_user_model()

        # Try to find existing admin by phone number (primary identifier)
        user = User.objects.filter(phone_number=PHONE_NUMBER).first()

        with transaction.atomic():
            if user:
                # UPDATE existing account
                for field, value in ADMIN_DEFAULTS.items():
                    if hasattr(user, field):
                        setattr(user, field, value)

                user.set_password(PASSWORD)
                user.save()

                self.stdout.write(self.style.SUCCESS(
                    f"✅ Admin account updated: phone={PHONE_NUMBER}"
                ))
            else:
                # CREATE new account
                create_kwargs = {
                    k: v for k, v in ADMIN_DEFAULTS.items()
                    if hasattr(User, k)
                }
                create_kwargs["phone_number"] = PHONE_NUMBER

                user = User(**create_kwargs)
                user.set_password(PASSWORD)
                user.save()

                self.stdout.write(self.style.SUCCESS(
                    f"✅ Admin account created: phone={PHONE_NUMBER}"
                ))

        # Final summary
        self.stdout.write("")
        self.stdout.write(self.style.HTTP_INFO("── Admin credentials ──"))
        self.stdout.write(f"  Phone    : {PHONE_NUMBER}")
        self.stdout.write(f"  Password : {PASSWORD}")
        self.stdout.write(f"  Username : {user.username}")
        self.stdout.write(f"  Email    : {getattr(user, 'email', '—')}")
        self.stdout.write(f"  Active   : {getattr(user, 'is_active', '—')}")
        self.stdout.write(f"  Staff    : {getattr(user, 'is_staff', '—')}")
        self.stdout.write(f"  Superuser: {getattr(user, 'is_superuser', '—')}")
        self.stdout.write("")
        self.stdout.write(self.style.WARNING(
            "⚠️  Change this password after first login in production!"
        ))