#!/usr/bin/env bash
set -Eeuo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR/backend"

echo "=== TR Hub V3 | Review Generated Migration ==="
python - <<'PY'
from pathlib import Path
files = sorted(Path("apps/accounts/migrations").glob("0003*.py"))
if not files:
    print("No 0003 migration file found. Run the Generate Missing Migration task first.")
    raise SystemExit(1)
for path in files:
    print(f"\n--- {path} ---")
    print(path.read_text())
PY
echo
echo "=== END OF REVIEW | No database changes made ==="
