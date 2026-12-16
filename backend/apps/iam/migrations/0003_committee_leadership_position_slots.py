from django.db import migrations, models
import django.db.models.deletion


LEADERSHIP_POSITION_CODES = (
    "CHAIR",
    "DEPUTY_CHAIR",
    "GOV_COORDINATOR",
    "DEPUTY_GOV_COORDINATOR",
)


def populate_leadership_slots(apps, schema_editor):
    Membership = apps.get_model("iam", "CommitteeMembership")
    Position = apps.get_model("iam", "OrganizationalPosition")
    leadership_ids = Position.objects.filter(code__in=LEADERSHIP_POSITION_CODES).values_list("id", flat=True)
    memberships = Membership.objects.filter(
        status="ACTIVE",
        user__is_active=True,
        position_id__in=leadership_ids,
    ).order_by("position_id", "pk")
    seen = set()
    for membership in memberships:
        if membership.position_id in seen:
            raise RuntimeError(
                "Multiple active memberships occupy the same leadership position; "
                "resolve duplicates before applying this migration."
            )
        seen.add(membership.position_id)
        membership.leadership_position_slot_id = membership.position_id
        membership.save(update_fields=["leadership_position_slot"])


class Migration(migrations.Migration):
    dependencies = [
        ("iam", "0002_seed_iam_catalog"),
    ]

    operations = [
        migrations.AddField(
            model_name="committeemembership",
            name="leadership_position_slot",
            field=models.OneToOneField(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="+",
                to="iam.organizationalposition",
            ),
        ),
        migrations.RunPython(
            populate_leadership_slots,
            migrations.RunPython.noop,
        ),
    ]
