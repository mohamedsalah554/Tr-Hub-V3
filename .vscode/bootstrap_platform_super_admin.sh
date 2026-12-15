#!/usr/bin/env bash
set -Eeuo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

export DJANGO_DEBUG=1
export DJANGO_SECRET_KEY="${DJANGO_SECRET_KEY:-codespaces-local-development-key-not-for-production}"
export DJANGO_ALLOWED_HOSTS="${DJANGO_ALLOWED_HOSTS:-localhost,127.0.0.1,0.0.0.0}"

echo "=== TR Hub V3 | Create the single Platform Super Admin ==="
echo "This task creates ONE platform account in the configured Supabase database."
echo "You will enter the username yourself. Password input is hidden."
echo "No email, committee membership, or committee role will be created."
echo

if [[ -z "${DATABASE_URL:-}" ]]; then
  echo "ERROR: DATABASE_URL is not available. No account was created."
  exit 2
fi

python -m pip install -r backend/requirements.txt
cd "$ROOT_DIR/backend"

echo "[1/3] Django configuration check..."
python manage.py check

echo
echo "[2/3] Checking that no platform Super Admin already exists..."
python manage.py shell -c "from apps.accounts.models import User; count=User.objects.filter(is_platform_super_admin=True).count(); print('Existing platform Super Admin accounts:', count); assert count == 0, 'STOP: a platform Super Admin already exists; no account created.'"

echo
echo "[3/3] Starting secure interactive account creation..."
python manage.py bootstrap_super_admin

echo
echo "Verifying the created account (username only; no password data)..."
python manage.py shell -c "from apps.accounts.models import User; qs=User.objects.filter(is_platform_super_admin=True); assert qs.count() == 1, 'Expected exactly one platform Super Admin.'; u=qs.get(); assert u.is_active, 'Platform Super Admin is not active.'; assert not u.is_staff and not u.is_superuser, 'Unexpected Django staff/superuser escalation.'; print('Platform Super Admin count: 1'); print('Username:', u.username); print('Active:', u.is_active); print('Django staff:', u.is_staff); print('Django superuser:', u.is_superuser); print('Committee membership created: no')"

echo
echo "=== SUCCESS: the single platform Super Admin was created and verified. ==="
