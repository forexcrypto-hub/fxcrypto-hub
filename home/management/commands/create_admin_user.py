from getpass import getpass

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = (
        "Create or update the primary Django administrator. "
        "The password is requested securely and is never stored in source code."
    )

    def add_arguments(self, parser):
        parser.add_argument("--username", default="theeforexcryptohub")
        parser.add_argument(
            "--email", default="theeforexcryptohub@gmail.com"
        )

    def handle(self, *args, **options):
        username = options["username"].strip()
        email = options["email"].strip().lower()

        if not username or not email:
            raise CommandError("Username and email are required.")

        User = get_user_model()
        user, created = User.objects.get_or_create(
            **{User.USERNAME_FIELD: username},
            defaults={"email": email},
        )

        password = getpass("Enter a NEW admin password (input hidden): ")
        confirmation = getpass("Confirm admin password: ")

        if not password:
            raise CommandError("Password cannot be empty.")
        if password != confirmation:
            raise CommandError("Passwords do not match.")

        user.email = email
        user.is_active = True
        user.is_staff = True
        user.is_superuser = True

        try:
            validate_password(password, user=user)
        except Exception as exc:
            user.is_staff = False if created else user.is_staff
            user.is_superuser = False if created else user.is_superuser
            raise CommandError(f"Password rejected: {exc}") from exc

        user.set_password(password)
        user.save()

        action = "Created" if created else "Updated"
        self.stdout.write(
            self.style.SUCCESS(
                f"{action} administrator '{username}' ({email}). "
                "Full Django admin access is enabled."
            )
        )
