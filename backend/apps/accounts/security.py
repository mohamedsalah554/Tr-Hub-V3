import secrets

from django.db import transaction

from apps.accounts.models import User


def generate_temporary_password():
    """Generate a high-entropy temporary password; callers must show it only once."""
    return secrets.token_urlsafe(24)


@transaction.atomic
def create_member_account(username):
    """Create a non-admin member account and return its one-time temporary password."""
    temporary_password = generate_temporary_password()
    user = User.objects.create_user(
        username=username,
        password=temporary_password,
        is_active=True,
        is_staff=False,
        is_superuser=False,
        is_platform_super_admin=False,
        must_change_password=True,
    )
    return user, temporary_password


@transaction.atomic
def reset_user_password_with_temporary_password(user):
    """Reset a user's password, require a first-login change, and revoke all sessions."""
    locked_user = User.objects.select_for_update().get(pk=user.pk)
    temporary_password = generate_temporary_password()
    locked_user.set_password(temporary_password)
    locked_user.must_change_password = True
    locked_user.session_version += 1
    locked_user.save(
        update_fields=["password", "must_change_password", "session_version"]
    )
    return locked_user, temporary_password


@transaction.atomic
def revoke_all_sessions(user):
    """Invalidate every currently issued session for a user."""
    locked_user = User.objects.select_for_update().get(pk=user.pk)
    locked_user.session_version += 1
    locked_user.save(update_fields=["session_version"])
    return locked_user


@transaction.atomic
def deactivate_user(user):
    """Disable an account and invalidate all of its existing sessions."""
    locked_user = User.objects.select_for_update().get(pk=user.pk)
    locked_user.is_active = False
    locked_user.session_version += 1
    locked_user.save(update_fields=["is_active", "session_version"])
    return locked_user
