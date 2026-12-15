#!/usr/bin/env bash
set -Eeuo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

# Safe, temporary development-only defaults for this diagnostic task.
# These values are not written to project settings or production secrets.
export DJANGO_DEBUG="${DJANGO_DEBUG:-1}"
export DJANGO_SECRET_KEY="${DJANGO_SECRET_KEY:-codespaces-local-diagnostic-only-key-2026-not-for-production}"

echo "=== TR Hub V3 | Safe Environment Check ==="
echo
echo "[1/5] Python"
python --version

echo
echo "[2/5] Backend dependencies"
python -m pip install -r backend/requirements.txt

echo
echo "[3/5] Django configuration"
cd backend
python manage.py check

echo
echo "[4/5] Migration drift"
python manage.py makemigrations --check --dry-run

echo
echo "[5/5] Database configuration"
if [[ -n "${DATABASE_URL:-}" ]]; then
  echo "DATABASE_URL is configured (value hidden)."
  python manage.py shell -c "from django.db import connection; connection.ensure_connection(); print('Database connection: OK'); print('PostgreSQL server version:', connection.pg_version)"
else
  echo "DATABASE_URL is missing; live Supabase connection check skipped."
fi

echo
echo "=== SAFE CHECK COMPLETED ==="
