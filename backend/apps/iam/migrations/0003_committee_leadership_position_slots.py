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


CREATE_LEADERSHIP_SYNC_TRIGGERS = [
    """
    CREATE OR REPLACE FUNCTION iam_sync_leadership_slot_from_membership()
    RETURNS trigger AS $body$
    BEGIN
        -- Lock both the old and new leadership positions in a stable order.
        -- This serializes acquisitions and releases, including bulk ORM updates.
        IF TG_OP = 'UPDATE' THEN
            PERFORM 1
              FROM iam_organizationalposition
             WHERE id IN (OLD.position_id, NEW.position_id)
               AND code IN ('CHAIR', 'DEPUTY_CHAIR', 'GOV_COORDINATOR', 'DEPUTY_GOV_COORDINATOR')
             ORDER BY id
             FOR UPDATE;
        ELSE
            PERFORM 1
              FROM iam_organizationalposition
             WHERE id = NEW.position_id
               AND code IN ('CHAIR', 'DEPUTY_CHAIR', 'GOV_COORDINATOR', 'DEPUTY_GOV_COORDINATOR')
             FOR UPDATE;
        END IF;

        IF NEW.status = 'ACTIVE'
           AND EXISTS (SELECT 1 FROM accounts_user WHERE id = NEW.user_id AND is_active = TRUE)
           AND EXISTS (
               SELECT 1 FROM iam_organizationalposition
               WHERE id = NEW.position_id
                 AND code IN ('CHAIR', 'DEPUTY_CHAIR', 'GOV_COORDINATOR', 'DEPUTY_GOV_COORDINATOR')
           )
        THEN
            IF EXISTS (
                SELECT 1
                  FROM iam_committeemembership AS other_membership
                 WHERE other_membership.leadership_position_slot_id = NEW.position_id
                   AND other_membership.user_id <> NEW.user_id
            ) THEN
                -- A previously inactive membership may be reactivated while
                -- another account holds the seat; it stays active but does
                -- not take that seat. New assignments and position changes
                -- must still fail when the seat is already occupied.
                IF TG_OP = 'UPDATE'
                   AND OLD.position_id = NEW.position_id
                   AND NEW.status = 'ACTIVE'
                   AND (
                       OLD.status <> 'ACTIVE'
                       OR OLD.leadership_position_slot_id IS NULL
                   )
                THEN
                    NEW.leadership_position_slot_id := NULL;
                ELSE
                    RAISE EXCEPTION 'Leadership position % already has an active holder', NEW.position_id
                        USING ERRCODE = '23505';
                END IF;
            ELSE
                NEW.leadership_position_slot_id := NEW.position_id;
            END IF;
        ELSE
            NEW.leadership_position_slot_id := NULL;
        END IF;
        RETURN NEW;
    END;
    $body$ LANGUAGE plpgsql
    """,
    """
    CREATE TRIGGER iam_membership_leadership_slot_sync
    BEFORE INSERT OR UPDATE OF user_id, position_id, status
    ON iam_committeemembership
    FOR EACH ROW EXECUTE FUNCTION iam_sync_leadership_slot_from_membership()
    """,
    """
    CREATE OR REPLACE FUNCTION iam_release_or_restore_user_leadership_slot()
    RETURNS trigger AS $body$
    DECLARE
        leadership_position_id bigint;
    BEGIN
        -- Lock the leadership position before checking whether its slot is free.
        -- This serializes concurrent account reactivations and membership writes.
        SELECT membership.position_id
          INTO leadership_position_id
          FROM iam_committeemembership AS membership
         WHERE membership.user_id = NEW.id
           AND membership.status = 'ACTIVE'
           AND EXISTS (
               SELECT 1 FROM iam_organizationalposition AS position
               WHERE position.id = membership.position_id
                 AND position.code IN ('CHAIR', 'DEPUTY_CHAIR', 'GOV_COORDINATOR', 'DEPUTY_GOV_COORDINATOR')
           )
         FOR UPDATE OF membership;

        IF leadership_position_id IS NOT NULL THEN
            -- Use the same membership-then-position lock order as the
            -- membership trigger to avoid deadlocks with concurrent updates.
            PERFORM 1
              FROM iam_organizationalposition
             WHERE id = leadership_position_id
             FOR UPDATE;
        END IF;

        UPDATE iam_committeemembership
           SET leadership_position_slot_id = CASE
               WHEN NEW.is_active = TRUE AND status = 'ACTIVE'
                AND position_id IN (
                    SELECT id FROM iam_organizationalposition
                    WHERE code IN ('CHAIR', 'DEPUTY_CHAIR', 'GOV_COORDINATOR', 'DEPUTY_GOV_COORDINATOR')
                )
                AND NOT EXISTS (
                    SELECT 1 FROM iam_committeemembership AS other_membership
                    WHERE other_membership.leadership_position_slot_id = iam_committeemembership.position_id
                      AND other_membership.user_id <> NEW.id
                )
               THEN position_id ELSE NULL END
         WHERE user_id = NEW.id;
        RETURN NEW;
    END;
    $body$ LANGUAGE plpgsql
    """,
    """
    CREATE TRIGGER iam_account_leadership_slot_sync
    AFTER UPDATE OF is_active ON accounts_user
    FOR EACH ROW
    WHEN (OLD.is_active IS DISTINCT FROM NEW.is_active)
    EXECUTE FUNCTION iam_release_or_restore_user_leadership_slot()
    """,
]

DROP_LEADERSHIP_SYNC_TRIGGERS = [
    "DROP TRIGGER IF EXISTS iam_account_leadership_slot_sync ON accounts_user",
    "DROP TRIGGER IF EXISTS iam_membership_leadership_slot_sync ON iam_committeemembership",
    "DROP FUNCTION IF EXISTS iam_release_or_restore_user_leadership_slot()",
    "DROP FUNCTION IF EXISTS iam_sync_leadership_slot_from_membership()",
]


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
        migrations.RunSQL(
            sql=CREATE_LEADERSHIP_SYNC_TRIGGERS,
            reverse_sql=DROP_LEADERSHIP_SYNC_TRIGGERS,
        ),
    ]
