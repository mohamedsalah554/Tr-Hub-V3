#!/usr/bin/env bash
set -Eeuo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

export DJANGO_DEBUG=1
export DJANGO_SECRET_KEY="${DJANGO_SECRET_KEY:-codespaces-local-development-only-key-not-for-production}"
export DJANGO_ALLOWED_HOSTS="${DJANGO_ALLOWED_HOSTS:-localhost,127.0.0.1,0.0.0.0}"

echo "=== TR Hub V3 | Starting Backend + Frontend ==="
echo "[1/4] Installing backend dependencies..."
python -m pip install -r backend/requirements.txt

echo
echo "[2/4] Installing frontend dependencies..."
cd frontend
npm install

echo
echo "[3/4] Starting Django backend on port 8000..."
cd "$ROOT_DIR/backend"
python manage.py runserver 0.0.0.0:8000 &
BACKEND_PID=$!

echo
echo "[4/4] Starting Vite frontend on port 5173..."
cd "$ROOT_DIR/frontend"
npm run dev -- --host 0.0.0.0 --port 5173 &
FRONTEND_PID=$!

cleanup() {
  echo
  echo "Stopping TR Hub V3 development servers..."
  kill "$BACKEND_PID" "$FRONTEND_PID" 2>/dev/null || true
  wait "$BACKEND_PID" "$FRONTEND_PID" 2>/dev/null || true
}
trap cleanup EXIT INT TERM

echo
echo "=============================================="
echo "Backend:  http://localhost:8000"
echo "Frontend: http://localhost:5173"
echo "Use the Codespaces PORTS tab to open the links."
echo "Press Ctrl+C in this terminal to stop both."
echo "=============================================="

wait
