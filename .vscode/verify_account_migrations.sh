#!/usr/bin/env bash
set -Eeuo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

echo "=== TR Hub V3 | Clean Account Migration State ==="
MIGRATION_DIR="backend/apps/accounts/migrations"

# These are known local generated conflict files. Never delete a tracked migration.
STALE_CANDIDATES=(
  "$MIGRATION_DIR/0003_alter_user_options.py"
  "$MIGRATION_DIR/0003_alter_user_options_alter_user_email.py"
)

echo "[1/4] Checking known stale local migration files..."
for migration in "${STALE_CANDIDATES[@]}"; do
  if [[ -f "$migration" ]]; then
    if git ls-files --error-unmatch "$migration" >/dev/null 2>&1; then
      echo "ERROR: Refusing to delete tracked migration: $migration"
      exit 1
    fi
    echo "Removing untracked generated migration: $migration"
    rm -- "$migration"
  fi
done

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
