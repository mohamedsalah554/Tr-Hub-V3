#!/usr/bin/env bash
set -Eeuo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR/backend"
export DJANGO_DEBUG=1
export DJANGO_SECRET_KEY="${DJANGO_SECRET_KEY:-codespaces-local-development-only-key-not-for-production}"

echo "=== TR Hub V3 | Verify Account Model Migration State ==="
python -m pip install -r requirements.txt
echo
echo "[1/3] Checking Django configuration..."
python manage.py check
echo
echo "[2/3] Checking whether model changes still require migrations..."
python manage.py makemigrations --check --dry-run
echo
echo "[3/3] Displaying migration files in accounts..."
ls -1 apps/accounts/migrations/
echo
echo "=== DONE | No migration generated or applied by this task ==="
