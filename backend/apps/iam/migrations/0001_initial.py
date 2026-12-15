from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion
from django.db.models import Q


class Migration(migrations.Migration):
    initial = True
    dependencies = [
        ("accounts", "0002_user_session_version_must_change_password"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]
    operations = [
        migrations.CreateModel(
            name="OrganizationalPosition",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("code", models.CharField(max_length=40, unique=True)),
                ("name_ar", models.CharField(max_length=120)),
                ("name_en", models.CharField(max_length=120)),
                ("sort_order", models.PositiveSmallIntegerField(default=0)),
                ("is_active", models.BooleanField(default=True)),
            ],
            options={"ordering": ["sort_order", "code"]},
        ),
        migrations.CreateModel(
            name="Role",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("code", models.CharField(max_length=32, unique=True)),
                ("name_ar", models.CharField(max_length=100)),
                ("name_en", models.CharField(max_length=100)),
                ("description", models.TextField(blank=True)),
                ("is_system", models.BooleanField(default=True)),
                ("is_active", models.BooleanField(default=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
        ),
        migrations.CreateModel(
            name="Permission",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("code", models.CharField(max_length=100, unique=True)),
                ("module", models.CharField(max_length=40)),
                ("action", models.CharField(max_length=40)),
                ("name_ar", models.CharField(max_length=120)),
                ("name_en", models.CharField(max_length=120)),
                ("description", models.TextField(blank=True)),
                ("is_sensitive", models.BooleanField(default=False)),
                ("is_active", models.BooleanField(default=True)),
            ],
            options={"ordering": ["module", "code"]},
        ),
        migrations.CreateModel(
            name="CommitteeMembership",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("status", models.CharField(choices=[("ACTIVE", "Active"), ("INACTIVE", "Inactive"), ("SUSPENDED", "Suspended")], default="ACTIVE", max_length=16)),
                ("joined_at", models.DateTimeField(blank=True, null=True)),
                ("ended_at", models.DateTimeField(blank=True, null=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("position", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="memberships", to="iam.organizationalposition")),
                ("user", models.OneToOneField(on_delete=django.db.models.deletion.PROTECT, related_name="committee_membership", to=settings.AUTH_USER_MODEL)),
            ],
            options={"constraints": [models.CheckConstraint(condition=Q(status="ACTIVE", ended_at__isnull=True) | Q(status__in=["INACTIVE", "SUSPENDED"]), name="iam_membership_active_has_no_end_date")]},
        ),
        migrations.CreateModel(
            name="MembershipRole",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("assigned_at", models.DateTimeField(auto_now_add=True)),
                ("revoked_at", models.DateTimeField(blank=True, null=True)),
                ("assigned_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="iam_roles_assigned", to=settings.AUTH_USER_MODEL)),
                ("membership", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="role_assignments", to="iam.committeemembership")),
                ("revoked_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="iam_roles_revoked", to=settings.AUTH_USER_MODEL)),
                ("role", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="membership_assignments", to="iam.role")),
            ],
            options={"constraints": [models.UniqueConstraint(condition=Q(revoked_at__isnull=True), fields=("membership", "role"), name="iam_unique_active_membership_role")]},
        ),
        migrations.CreateModel(
            name="RolePermission",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("permission", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="role_links", to="iam.permission")),
                ("role", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="permission_links", to="iam.role")),
            ],
            options={"constraints": [models.UniqueConstraint(fields=("role", "permission"), name="iam_unique_role_permission")]},
        ),
        migrations.CreateModel(
            name="MembershipPermissionGrant",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("effect", models.CharField(choices=[("ALLOW", "Allow"), ("DENY", "Deny")], max_length=8)),
                ("reason", models.TextField()),
                ("granted_at", models.DateTimeField(auto_now_add=True)),
                ("expires_at", models.DateTimeField(blank=True, null=True)),
                ("revoked_at", models.DateTimeField(blank=True, null=True)),
                ("granted_by", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="iam_grants_made", to=settings.AUTH_USER_MODEL)),
                ("membership", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="permission_grants", to="iam.committeemembership")),
                ("permission", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="membership_grants", to="iam.permission")),
                ("revoked_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="iam_grants_revoked", to=settings.AUTH_USER_MODEL)),
            ],
            options={
                "indexes": [models.Index(fields=["membership", "permission", "revoked_at"], name="iam_grant_lookup_idx")],
                "constraints": [
                    models.UniqueConstraint(condition=Q(revoked_at__isnull=True), fields=("membership", "permission"), name="iam_unique_active_member_grant"),
                    models.CheckConstraint(condition=~Q(reason=""), name="iam_grant_reason_required"),
                ],
            },
        ),
        migrations.AddIndex(model_name="permission", index=models.Index(fields=["module", "action"], name="iam_perm_module_action_idx")),
    ]
