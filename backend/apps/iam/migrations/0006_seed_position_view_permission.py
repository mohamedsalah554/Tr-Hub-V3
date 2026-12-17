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
    # Keep the catalog row if role customizations already reference it.
    Permission = apps.get_model("iam", "Permission")
    RolePermission = apps.get_model("iam", "RolePermission")
    MembershipPermissionGrant = apps.get_model("iam", "MembershipPermissionGrant")
    has_role_customization = RolePermission.objects.filter(permission__code="iam.positions.view").exists()
    has_member_grant = MembershipPermissionGrant.objects.filter(permission__code="iam.positions.view").exists()
    if not has_role_customization and not has_member_grant:
        Permission.objects.filter(code="iam.positions.view").delete()


class Migration(migrations.Migration):
    dependencies = [("iam", "0005_membership_end_details")]

    operations = [migrations.RunPython(seed_position_view_permission, reverse_seed_position_view_permission)]
