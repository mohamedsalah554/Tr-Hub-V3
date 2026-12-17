from django.conf import settings
from django.db import models
from django.db.models import Q


LEADERSHIP_POSITION_CODES = frozenset({
    "CHAIR",
    "DEPUTY_CHAIR",
    "GOV_COORDINATOR",
    "DEPUTY_GOV_COORDINATOR",
})


class OrganizationalPosition(models.Model):
    code = models.CharField(max_length=40, unique=True)
    name_ar = models.CharField(max_length=120)
    name_en = models.CharField(max_length=120)
    sort_order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["sort_order", "code"]

    def __str__(self):
        return self.code


class CommitteeMembership(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        INACTIVE = "INACTIVE", "Inactive"
        SUSPENDED = "SUSPENDED", "Suspended"

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="committee_membership")
    position = models.ForeignKey(OrganizationalPosition, on_delete=models.PROTECT, related_name="memberships")
    # A nullable unique slot enforces one active holder per leadership position.
    # The slot is occupied only while both account and membership are active.
    # MEMBER memberships keep this field NULL, so any number of members is allowed.
    leadership_position_slot = models.OneToOneField(
        OrganizationalPosition,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="+",
    )
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.ACTIVE)
    joined_at = models.DateTimeField(null=True, blank=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    end_reason = models.CharField(
        max_length=40,
        choices=[
            ("RESIGNATION", "Resignation"),
            ("TERM_END", "Term end"),
            ("ADMINISTRATIVE_DECISION", "Administrative decision"),
            ("REMOVAL", "Removal"),
            ("VOLUNTARY_WITHDRAWAL", "Voluntary withdrawal"),
            ("INACTIVITY", "Inactivity"),
            ("OTHER", "Other"),
        ],
        null=True,
        blank=True,
    )
    end_decision_number = models.CharField(max_length=100, blank=True)
    end_approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="iam_membership_end_approvals",
    )
    end_approved_authority = models.CharField(max_length=200, blank=True)
    end_notes = models.TextField(blank=True)
    ended_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="iam_membership_ends_recorded",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(status="ACTIVE", ended_at__isnull=True) | Q(status__in=["INACTIVE", "SUSPENDED"]),
                name="iam_membership_active_has_no_end_date",
            ),
            models.CheckConstraint(
                condition=~Q(status="INACTIVE") | Q(ended_at__isnull=False, end_reason__isnull=False),
                name="iam_inactive_membership_end_details_required",
            ),
            models.CheckConstraint(
                condition=Q(end_reason__isnull=True) | Q(
                    end_reason__in=[
                        "RESIGNATION",
                        "TERM_END",
                        "ADMINISTRATIVE_DECISION",
                        "REMOVAL",
                        "VOLUNTARY_WITHDRAWAL",
                        "INACTIVITY",
                        "OTHER",
                    ]
                ),
                name="iam_membership_end_reason_valid",
            ),
            models.CheckConstraint(
                condition=~Q(end_reason="OTHER") | ~Q(end_notes=""),
                name="iam_membership_other_end_reason_notes_required",
            ),
        ]

    def save(self, *args, **kwargs):
        position_code = None
        if self.position_id:
            position_code = OrganizationalPosition.objects.only("code").get(pk=self.position_id).code
        account_is_active = self.user.is_active if self.user_id else False
        if (
            self.status == self.Status.ACTIVE
            and account_is_active
            and position_code in LEADERSHIP_POSITION_CODES
        ):
            self.leadership_position_slot_id = self.position_id
        else:
            self.leadership_position_slot_id = None
        update_fields = kwargs.get("update_fields")
        if update_fields is not None:
            kwargs["update_fields"] = set(update_fields) | {"leadership_position_slot"}
        return super().save(*args, **kwargs)

    @property
    def is_access_active(self):
        return self.status == self.Status.ACTIVE and self.user.is_active

    def __str__(self):
        return f"{self.user_id}:{self.position.code}"


class Role(models.Model):
    code = models.CharField(max_length=32, unique=True)
    name_ar = models.CharField(max_length=100)
    name_en = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    is_system = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.code


class MembershipRole(models.Model):
    membership = models.ForeignKey(CommitteeMembership, on_delete=models.PROTECT, related_name="role_assignments")
    role = models.ForeignKey(Role, on_delete=models.PROTECT, related_name="membership_assignments")
    assigned_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT, related_name="iam_roles_assigned")
    assigned_at = models.DateTimeField(auto_now_add=True)
    revoked_at = models.DateTimeField(null=True, blank=True)
    revoked_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT, related_name="iam_roles_revoked")

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["membership"], condition=Q(revoked_at__isnull=True), name="iam_one_active_role_per_membership")
        ]


class Permission(models.Model):
    code = models.CharField(max_length=100, unique=True)
    module = models.CharField(max_length=40)
    action = models.CharField(max_length=40)
    name_ar = models.CharField(max_length=120)
    name_en = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    is_sensitive = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["module", "code"]
        indexes = [models.Index(fields=["module", "action"], name="iam_perm_module_action_idx")]

    def __str__(self):
        return self.code


class RolePermission(models.Model):
    class Effect(models.TextChoices):
        ALLOW = "ALLOW", "Allow"
        DENY = "DENY", "Deny"

    role = models.ForeignKey(Role, on_delete=models.PROTECT, related_name="permission_links")
    permission = models.ForeignKey(Permission, on_delete=models.PROTECT, related_name="role_links")
    effect = models.CharField(max_length=8, choices=Effect.choices, default=Effect.ALLOW)
    reason = models.TextField()
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="iam_role_customizations_created",
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="iam_role_customizations_updated",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["role", "permission"], name="iam_unique_role_permission"),
            models.CheckConstraint(condition=Q(effect__in=["ALLOW", "DENY"]), name="iam_role_permission_effect_valid"),
            models.CheckConstraint(condition=~Q(reason=""), name="iam_role_permission_reason_required"),
        ]


class MembershipPermissionGrant(models.Model):
    class Effect(models.TextChoices):
        ALLOW = "ALLOW", "Allow"
        DENY = "DENY", "Deny"

    membership = models.ForeignKey(CommitteeMembership, on_delete=models.PROTECT, related_name="permission_grants")
    permission = models.ForeignKey(Permission, on_delete=models.PROTECT, related_name="membership_grants")
    effect = models.CharField(max_length=8, choices=Effect.choices)
    reason = models.TextField()
    granted_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="iam_grants_made")
    granted_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    revoked_at = models.DateTimeField(null=True, blank=True)
    revoked_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT, related_name="iam_grants_revoked")

    class Meta:
        indexes = [
            models.Index(fields=["membership", "permission", "revoked_at"], name="iam_grant_lookup_idx")
        ]
        constraints = [
            models.UniqueConstraint(fields=["membership", "permission"], condition=Q(revoked_at__isnull=True), name="iam_unique_active_member_grant"),
            models.CheckConstraint(condition=~Q(reason=""), name="iam_grant_reason_required"),
        ]
