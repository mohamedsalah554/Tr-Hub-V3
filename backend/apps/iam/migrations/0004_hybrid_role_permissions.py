from django.conf import settings
from django.db import migrations, models
from django.db.models import Count, Q
import django.db.models.deletion


def assert_single_active_role_per_membership(apps, schema_editor):
    MembershipRole = apps.get_model("iam", "MembershipRole")
    duplicates = list(
        MembershipRole.objects.filter(revoked_at__isnull=True)
        .values("membership_id")
        .annotate(active_count=Count("id"))
        .filter(active_count__gt=1)
        .order_by("membership_id")
    )
    if duplicates:
        membership_ids = ", ".join(str(row["membership_id"]) for row in duplicates)
        raise RuntimeError(
            "Cannot enforce one active role per membership. "
            f"Resolve multiple active role assignments for membership IDs: {membership_ids}"
        )


class Migration(migrations.Migration):
    dependencies = [
        ("iam", "0003_committee_leadership_position_slots"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.RunPython(
            assert_single_active_role_per_membership,
            migrations.RunPython.noop,
        ),
        migrations.RemoveConstraint(
            model_name="membershiprole",
            name="iam_unique_active_membership_role",
        ),
        migrations.AddConstraint(
            model_name="membershiprole",
            constraint=models.UniqueConstraint(
                fields=("membership",),
                condition=Q(revoked_at__isnull=True),
                name="iam_one_active_role_per_membership",
            ),
        ),
        migrations.AddField(
            model_name="rolepermission",
            name="effect",
            field=models.CharField(
                choices=[("ALLOW", "Allow"), ("DENY", "Deny")],
                default="ALLOW",
                max_length=8,
            ),
        ),
        migrations.AddField(
            model_name="rolepermission",
            name="reason",
            field=models.TextField(default="Legacy role permission customization"),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="rolepermission",
            name="created_by",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="iam_role_customizations_created",
                to=settings.AUTH_USER_MODEL,
            ),
        ),
        migrations.AddField(
            model_name="rolepermission",
            name="updated_by",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="iam_role_customizations_updated",
                to=settings.AUTH_USER_MODEL,
            ),
        ),
        migrations.AddField(
            model_name="rolepermission",
            name="created_at",
            field=models.DateTimeField(auto_now_add=True),
        ),
        migrations.AddField(
            model_name="rolepermission",
            name="updated_at",
            field=models.DateTimeField(auto_now=True),
        ),
        migrations.AddConstraint(
            model_name="rolepermission",
            constraint=models.CheckConstraint(
                condition=Q(effect__in=["ALLOW", "DENY"]),
                name="iam_role_permission_effect_valid",
            ),
        ),
        migrations.AddConstraint(
            model_name="rolepermission",
            constraint=models.CheckConstraint(
                condition=~Q(reason=""),
                name="iam_role_permission_reason_required",
            ),
        ),
    ]
