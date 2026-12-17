from django.conf import settings
from django.db import migrations, models
from django.db.models import Q
from django.utils import timezone
import django.db.models.deletion


def backfill_legacy_inactive_memberships(apps, schema_editor):
    CommitteeMembership = apps.get_model("iam", "CommitteeMembership")
    database = schema_editor.connection.alias
    legacy_rows = CommitteeMembership.objects.using(database).filter(status="INACTIVE")
    for membership in legacy_rows.iterator():
        updates = {}
        if membership.ended_at is None:
            updates["ended_at"] = membership.updated_at or timezone.now()
        if not membership.end_reason:
            updates["end_reason"] = "OTHER"
            updates["end_notes"] = (
                "Legacy deactivation before structured end details were captured."
            )
        if updates:
            CommitteeMembership.objects.using(database).filter(pk=membership.pk).update(
                **updates
            )


class Migration(migrations.Migration):
    dependencies = [
        ("iam", "0004_hybrid_role_permissions"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AddField(
            model_name="committeemembership",
            name="end_reason",
            field=models.CharField(
                blank=True,
                choices=[
                    ("RESIGNATION", "Resignation"),
                    ("TERM_END", "Term end"),
                    ("ADMINISTRATIVE_DECISION", "Administrative decision"),
                    ("REMOVAL", "Removal"),
                    ("VOLUNTARY_WITHDRAWAL", "Voluntary withdrawal"),
                    ("INACTIVITY", "Inactivity"),
                    ("OTHER", "Other"),
                ],
                max_length=40,
                null=True,
            ),
        ),
        migrations.AddField(
            model_name="committeemembership",
            name="end_decision_number",
            field=models.CharField(blank=True, default="", max_length=100),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="committeemembership",
            name="end_approved_by",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="iam_membership_end_approvals",
                to=settings.AUTH_USER_MODEL,
            ),
        ),
        migrations.AddField(
            model_name="committeemembership",
            name="end_approved_authority",
            field=models.CharField(blank=True, default="", max_length=200),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="committeemembership",
            name="end_notes",
            field=models.TextField(blank=True, default=""),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="committeemembership",
            name="ended_by",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="iam_membership_ends_recorded",
                to=settings.AUTH_USER_MODEL,
            ),
        ),
        migrations.RunPython(
            backfill_legacy_inactive_memberships,
            migrations.RunPython.noop,
        ),
        migrations.AddConstraint(
            model_name="committeemembership",
            constraint=models.CheckConstraint(
                condition=~Q(status="INACTIVE")
                | Q(ended_at__isnull=False, end_reason__isnull=False),
                name="iam_inactive_membership_end_details_required",
            ),
        ),
        migrations.AddConstraint(
            model_name="committeemembership",
            constraint=models.CheckConstraint(
                condition=Q(end_reason__isnull=True)
                | Q(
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
        ),
        migrations.AddConstraint(
            model_name="committeemembership",
            constraint=models.CheckConstraint(
                condition=~Q(end_reason="OTHER") | ~Q(end_notes=""),
                name="iam_membership_other_end_reason_notes_required",
            ),
        ),
    ]
