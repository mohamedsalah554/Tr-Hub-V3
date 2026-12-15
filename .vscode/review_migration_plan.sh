#!/usr/bin/env bash
set -Eeuo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"
export DJANGO_DEBUG=1
export DJANGO_SECRET_KEY="${DJANGO_SECRET_KEY:-codespaces-local-development-key-not-for-production}"
export DJANGO_ALLOWED_HOSTS="${DJANGO_ALLOWED_HOSTS:-localhost,127.0.0.1,0.0.0.0}"

echo "=== TR Hub V3 | Database Migration Plan Review (READ-ONLY) ==="
echo "This task does NOT apply migrations or modify database records."
python -m pip install -r backend/requirements.txt
cd "$ROOT_DIR/backend"

echo
echo "[1/4] Django configuration check..."
python manage.py check

echo
echo "[2/4] Migration drift check..."
python manage.py makemigrations --check --dry-run

echo
echo "[3/4] Read-only database and migration status..."
python manage.py shell -c "from django.db import connection; connection.ensure_connection(); c=connection.cursor(); c.execute('SELECT current_database(), current_user, current_setting(\'server_version\')'); row=c.fetchone(); print('Database:', row[0]); print('Connected role:', row[1]); print('PostgreSQL:', row[2]); c.execute(\"SELECT count(*) FROM information_schema.tables WHERE table_schema='public' AND table_type='BASE TABLE'\"); print('Public base tables:', c.fetchone()[0])"

echo
echo "[4/4] Planned migrations only (NOT EXECUTED)..."
python manage.py showmigrations --plan
echo
python manage.py migrate --plan
echo
echo "=== REVIEW COMPLETE: no migrations applied; no database writes performed. ==="
