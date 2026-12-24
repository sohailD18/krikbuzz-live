import os
from django.core.management.base import BaseCommand
from accounts.models import User


class Command(BaseCommand):
    def handle(self, *args, **opts):
        email, pw = os.getenv("ADMIN_EMAIL"), os.getenv("ADMIN_PASSWORD")
        if not email or not pw:
            self.stdout.write("ADMIN_EMAIL/ADMIN_PASSWORD not set, skipping")
            return
        u, _ = User.objects.get_or_create(email=email.lower(), defaults={"name": "Admin"})
        u.role, u.is_staff, u.is_superuser = "admin", True, True
        u.set_password(pw)
        u.save()
        self.stdout.write("admin ready")