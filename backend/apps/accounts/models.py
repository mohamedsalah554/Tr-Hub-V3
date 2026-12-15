from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models import Q

class User(AbstractUser):
    """Authentication identity, intentionally independent from committee membership."""
    email = models.EmailField(blank=True)
    is_platform_super_admin = models.BooleanField(default=False, editable=False)
    session_version = models.PositiveIntegerField(default=1)
    must_change_password = models.BooleanField(default=False)

    @property
    def display_name(self) -> str:
        return self.username

    class Meta:
        constraints = [models.UniqueConstraint(fields=["is_platform_super_admin"], condition=Q(is_platform_super_admin=True), name="one_platform_super_admin_only")]
