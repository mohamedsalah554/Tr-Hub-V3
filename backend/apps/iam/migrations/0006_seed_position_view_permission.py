from django.db import migrations


def seed_position_view_permission(apps, schema_editor):
    Permission = apps.get_model("iam", "Permission")
    Permission.objects.update_or_create(
        code="iam.positions.view",
        defaults={
            "module": "iam",
            "action": "view",
            "name_ar": "عرض المناصب التنظيمية",
            "name_en": "View organizational positions",
            "is_sensitive": False,
            "is_active": True,
        },
    )


def reverse_seed_position_view_permission(apps, schema_editor):
    Permission = apps.get_model("iam", "Permission")
    Permission.objects.filter(code="iam.positions.view").delete()


class Migration(migrations.Migration):
    dependencies = [("iam", "0005_membership_end_details")]

    operations = [migrations.RunPython(seed_position_view_permission, reverse_seed_position_view_permission)]
