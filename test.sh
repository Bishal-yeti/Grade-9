#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "=== 1. Running Backend, Math Verifier & Integration Tests (pytest) ==="
(cd "$ROOT_DIR/backend" && PYTHONPATH=. ./.venv/bin/pytest -v)

echo ""
echo "=== 2. Running Frontend Build & Component Tests (tsc + vitest) ==="
(cd "$ROOT_DIR/frontend" && npm run build && npx vitest run)

echo ""
echo "=== 3. Running Live Browser E2E Tests (Playwright) ==="
# Use isolated temp DB for clean E2E run
E2E_DB="/tmp/yeti_math_e2e_$$.db"
DATABASE_URL="sqlite:///$E2E_DB" "$ROOT_DIR/backend/.venv/bin/uvicorn" app.main:app --app-dir "$ROOT_DIR/backend" --host 127.0.0.1 --port 8000 >/tmp/yeti_e2e_backend.log 2>&1 &
BE_PID=$!
(cd "$ROOT_DIR/frontend" && npm run dev -- --host 127.0.0.1 --port 5173 >/tmp/yeti_e2e_frontend.log 2>&1) &
FE_PID=$!

cleanup() {
  pkill -P "$FE_PID" 2>/dev/null || true
  pkill -P "$BE_PID" 2>/dev/null || true
  kill "$BE_PID" "$FE_PID" 2>/dev/null || true
  rm -f "$E2E_DB" "${E2E_DB}-wal" "${E2E_DB}-shm"
}
trap cleanup EXIT

for i in $(seq 1 40); do
  if curl -sf http://127.0.0.1:8000/api/health >/dev/null 2>&1 && curl -sf http://127.0.0.1:5173 >/dev/null 2>&1; then
    break
  fi
  sleep 0.5
done

python3 "$ROOT_DIR/e2e/test_browser_e2e.py"
echo "=== ALL AUTOMATED TEST SUITES PASSED ==="
