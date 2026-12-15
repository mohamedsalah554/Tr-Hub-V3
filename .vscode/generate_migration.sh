#!/usr/bin/env bash
set -Eeuo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR/backend"
export DJANGO_DEBUG=1
export DJANGO_SECRET_KEY="${DJANGO_SECRET_KEY:-codespaces-local-development-only-key-not-for-production}"
echo "=== Generate missing accounts migration (local workspace only) ==="
python -m pip install -r requirements.txt
python manage.py makemigrations accounts
echo
echo "Migration file generated locally. No database migration was applied."
echo "Review the new file before committing or applying anything."
