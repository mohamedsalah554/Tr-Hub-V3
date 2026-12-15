#!/usr/bin/env bash
set -Eeuo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

echo "=== TR Hub V3 | Clean Account Migration State ==="
MIGRATION="backend/apps/accounts/migrations/0003_alter_user_options.py"

if [[ -f "$MIGRATION" ]]; then
  echo "[1/4] Removing the locally generated, untracked migration:"
  echo "      $MIGRATION"
  rm -- "$MIGRATION"
else
  echo "[1/4] No stale generated 0003 migration found."
fi

cd "$ROOT_DIR/backend"
export DJANGO_DEBUG=1
export DJANGO_SECRET_KEY="${DJANGO_SECRET_KEY:-codespaces-local-development-only-key-not-for-production}"

echo
echo "[2/4] Checking Django configuration..."
python manage.py check

echo
echo "[3/4] Verifying migration state (dry run only)..."
python manage.py makemigrations --check --dry-run

echo
echo "[4/4] Listing committed account migrations..."
find apps/accounts/migrations -maxdepth 1 -type f -name '*.py' ! -name '__init__.py' -print | sort

echo
echo "=== SUCCESS: no migration was generated or applied; database unchanged. ==="
