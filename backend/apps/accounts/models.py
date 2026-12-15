from django.contrib.auth.models import AbstractUser, UserManager
from django.db import models
from django.db.models import Q


class UsernameOnlyUserManager(UserManager):
    """User manager that creates accounts without an email field."""

    use_in_migrations = False

    def _create_user(self, username, email=None, password=None, **extra_fields):
        extra_fields.pop("email", None)
        if not username:
            raise ValueError("The username must be set")
        user = self.model(username=username, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user


class User(AbstractUser):
    """Username/password identity, intentionally independent from committee membership."""

    email = None
    objects = UsernameOnlyUserManager()

    is_platform_super_admin = models.BooleanField(default=False, editable=False)
    session_version = models.PositiveIntegerField(default=1)
    must_change_password = models.BooleanField(default=False)

    @property
    def display_name(self) -> str:
        return self.username

    class Meta(AbstractUser.Meta):
        constraints = [
            models.UniqueConstraint(
                fields=["is_platform_super_admin"],
                condition=Q(is_platform_super_admin=True),
                name="one_platform_super_admin_only",
            )
        ]
