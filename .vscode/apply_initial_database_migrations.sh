#!/usr/bin/env bash
set -Eeuo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"
export DJANGO_DEBUG=1
export DJANGO_SECRET_KEY="${DJANGO_SECRET_KEY:-codespaces-local-development-key-not-for-production}"
export DJANGO_ALLOWED_HOSTS="${DJANGO_ALLOWED_HOSTS:-localhost,127.0.0.1,0.0.0.0}"

echo "=== TR Hub V3 | Apply Initial Database Migrations ==="
echo "This task creates the initial Django schema in the configured Supabase database."
echo "It does not create a Super Admin or committee member."

if [[ -z "${DATABASE_URL:-}" ]]; then
  echo "ERROR: DATABASE_URL is not available. No changes were made."
  exit 2
fi

python -m pip install -r backend/requirements.txt
cd "$ROOT_DIR/backend"

echo
echo "[1/5] Django configuration check..."
python manage.py check

echo
echo "[2/5] Checking model/migration consistency..."
python manage.py makemigrations --check --dry-run

echo
echo "[3/5] Safety check: confirm target database is empty..."
python manage.py shell -c "from django.db import connection; connection.ensure_connection(); c=connection.cursor(); c.execute('SELECT current_database(), current_user'); row=c.fetchone(); print('Target database:', row[0]); print('Connected role:', row[1]); c.execute(\"SELECT count(*) FROM information_schema.tables WHERE table_schema='public' AND table_type='BASE TABLE'\"); n=c.fetchone()[0]; print('Existing public tables:', n); assert n == 0, 'STOP: public schema is not empty; no migrations applied.'"

echo
echo "[4/5] Applying Django migrations to Supabase..."
python manage.py migrate --noinput

echo
echo "[5/5] Verifying applied migrations..."
python manage.py showmigrations
python manage.py shell -c "from django.db import connection; c=connection.cursor(); c.execute(\"SELECT count(*) FROM information_schema.tables WHERE table_schema='public' AND table_type='BASE TABLE'\"); print('Public tables created:', c.fetchone()[0]); c.execute(\"SELECT app, name FROM django_migrations ORDER BY app, name\"); rows=c.fetchall(); print('Recorded migrations:', len(rows)); print('Accounts migrations:', sum(1 for app, name in rows if app == 'accounts')); print('IAM migrations:', sum(1 for app, name in rows if app == 'iam'))"

echo
echo "=== SUCCESS: initial Django migrations applied and verified. ==="
