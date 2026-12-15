from getpass import getpass
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import IntegrityError, transaction
from apps.accounts.models import User

class Command(BaseCommand):
    help = "Create the single TR Hub V3 platform Super Admin during internal setup."

    def add_arguments(self, parser):
        parser.add_argument("--username", required=True)

    def handle(self, *args, **options):
        username = options["username"].strip()
        if not username:
            raise CommandError("Username cannot be empty.")
        if User.objects.filter(is_platform_super_admin=True).exists():
            raise CommandError("The platform Super Admin has already been created.")
        if User.objects.filter(username__iexact=username).exists():
            raise CommandError("This username is already in use.")
        password = getpass("Password: ")
        confirmation = getpass("Confirm password: ")
        if not password or password != confirmation:
            raise CommandError("Passwords are empty or do not match.")
        candidate = User(username=username)
        try:
            validate_password(password, user=candidate)
        except ValidationError as exc:
            raise CommandError(" ".join(exc.messages)) from exc
        try:
            with transaction.atomic():
                user = User.objects.create_user(username=username, password=password)
                user.is_platform_super_admin = True
                user.save(update_fields=["is_platform_super_admin"])
        except IntegrityError as exc:
            raise CommandError("A platform Super Admin already exists.") from exc
        self.stdout.write(self.style.SUCCESS(f"Platform Super Admin '{user.username}' created."))
