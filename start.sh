#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "Starting YETI MATH LAB – Nepal Grade 9 Optional Mathematics..."

# Start FastAPI backend
(
  cd "$ROOT_DIR/backend"
  exec ./.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000
) &
BACKEND_PID=$!

# Wait for backend health
for i in $(seq 1 30); do
  if curl -sf http://127.0.0.1:8000/api/health >/dev/null 2>&1; then
    echo "Backend ready at http://127.0.0.1:8000"
    break
  fi
  sleep 0.5
done

# Start Vite React frontend
(
  cd "$ROOT_DIR/frontend"
  exec npm run dev -- --host 127.0.0.1 --port 5173
) &
FRONTEND_PID=$!

trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null || true" EXIT INT TERM

echo "Frontend ready at http://127.0.0.1:5173"
echo "Press Ctrl+C to stop both servers."
wait
