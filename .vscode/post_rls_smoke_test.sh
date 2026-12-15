#!/usr/bin/env bash
set -Eeuo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

export DJANGO_DEBUG=1
export DJANGO_SECRET_KEY="${DJANGO_SECRET_KEY:-codespaces-local-development-key-not-for-production}"
export DJANGO_ALLOWED_HOSTS="${DJANGO_ALLOWED_HOSTS:-localhost,127.0.0.1,0.0.0.0}"

echo "=== TR Hub V3 | Post-RLS Django + Database Smoke Test (Read-only) ==="
if [[ -z "${DATABASE_URL:-}" ]]; then
  echo "ERROR: DATABASE_URL is not available. No checks against Supabase were performed."
  exit 2
fi

python -m pip install -r backend/requirements.txt
cd "$ROOT_DIR/backend"

echo
echo "[1/4] Django system check..."
python manage.py check

echo
echo "[2/4] Model/migration consistency..."
python manage.py makemigrations --check --dry-run

echo
echo "[3/4] Django ORM and PostgreSQL read checks..."
python manage.py shell <<'PY'
from django.apps import apps
from django.db import connection, transaction

connection.ensure_connection()
with transaction.atomic():
    with connection.cursor() as cursor:
        cursor.execute("SELECT current_database(), current_user, version()")
        database, role, version = cursor.fetchone()
        print(f"Database: {database}")
        print(f"Connected role: {role}")
        print(f"Server: {version.splitlines()[0]}")
        cursor.execute("SELECT 1")
        assert cursor.fetchone()[0] == 1
        cursor.execute("""
            SELECT count(*)
            FROM pg_class c
            JOIN pg_namespace n ON n.oid = c.relnamespace
            WHERE n.nspname = 'public'
              AND c.relkind = 'r'
              AND NOT c.relrowsecurity
        """)
        rls_disabled = cursor.fetchone()[0]
        cursor.execute("""
            SELECT count(*)
            FROM information_schema.role_table_grants
            WHERE table_schema = 'public'
              AND grantee IN ('anon', 'authenticated')
        """)
        api_grants = cursor.fetchone()[0]
        cursor.execute("""
            SELECT count(*)
            FROM information_schema.columns
            WHERE table_schema = 'public'
              AND table_name = 'accounts_user'
              AND column_name = 'email'
        """)
        email_columns = cursor.fetchone()[0]
        cursor.execute("SELECT count(*) FROM django_migrations")
        migration_count = cursor.fetchone()[0]

    print(f"Public tables with RLS disabled: {rls_disabled}")
    print(f"Public table grants to anon/authenticated: {api_grants}")
    print(f"accounts_user email columns: {email_columns}")
    print(f"Recorded Django migrations: {migration_count}")

    assert rls_disabled == 0, "RLS check failed: at least one public table has RLS disabled."
    assert api_grants == 0, "Privilege check failed: anon/authenticated still have table grants."
    assert email_columns == 0, "Username-only check failed: accounts_user.email exists."
    assert migration_count > 0, "No Django migrations are recorded."

    for label, model_name in (
        ("User", "accounts.User"),
        ("Organizational positions", "iam.OrganizationalPosition"),
        ("IAM roles", "iam.Role"),
        ("IAM permissions", "iam.Permission"),
    ):
        model = apps.get_model(model_name)
        print(f"{label} rows (read-only ORM): {model.objects.count()}")

print("Read-only database checks: PASS")
PY

echo
echo "[4/4] Migration state..."
python manage.py showmigrations

echo
echo "=== SUCCESS: Django can access Supabase after RLS lockdown; no schema or data changes were made. ==="
