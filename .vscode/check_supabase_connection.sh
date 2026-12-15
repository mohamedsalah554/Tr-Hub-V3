#!/usr/bin/env bash
set -Eeuo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

export DJANGO_DEBUG=1
export DJANGO_SECRET_KEY="${DJANGO_SECRET_KEY:-codespaces-local-development-key-not-for-production}"
export DJANGO_ALLOWED_HOSTS="${DJANGO_ALLOWED_HOSTS:-localhost,127.0.0.1,0.0.0.0}"

echo "=== TR Hub V3 | Supabase Read-only Connection Check ==="
echo "[1/3] Installing backend requirements..."
python -m pip install -r backend/requirements.txt

cd "$ROOT_DIR/backend"
echo
echo "[2/3] Checking Django configuration..."
python manage.py check

echo
echo "[3/3] Testing database connection without changing data..."
if [[ -z "${DATABASE_URL:-}" ]]; then
  echo "DATABASE_URL is not available in this Codespace."
  echo "No database connection was attempted. Add it as a Codespaces secret, then restart the Codespace."
  exit 2
fi

python manage.py shell -c "from django.db import connection; connection.ensure_connection(); print('Database connection: OK'); print('Database vendor:', connection.vendor); print('PostgreSQL server version:', connection.pg_version); c=connection.cursor(); c.execute('SELECT current_database(), current_user'); row=c.fetchone(); print('Database:', row[0]); print('Connected role:', row[1])"

echo
echo "=== SUCCESS: connection verified; no migrations or writes performed. ==="
