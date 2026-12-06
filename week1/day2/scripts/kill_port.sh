#!/usr/bin/env bash
# Kill any process listening on a given TCP port (default: 8000).
#
# Usage (from inside week1/day2/):
#   ./scripts/kill_port.sh        # frees port 8000 (FastAPI / uvicorn)
#   ./scripts/kill_port.sh 8501   # frees port 8501 (Streamlit)

set -euo pipefail

PORT="${1:-8000}"

if ! [[ "$PORT" =~ ^[0-9]+$ ]]; then
  echo "Usage: $0 [port_number]  (example: $0 8000)"
  exit 1
fi

PIDS=$(lsof -ti :"$PORT" 2>/dev/null || true)

if [ -z "$PIDS" ]; then
  echo "No process is using port $PORT."
  exit 0
fi

echo "Stopping process(es) on port $PORT: $PIDS"
# shellcheck disable=SC2086
kill -9 $PIDS
echo "Port $PORT is now free."
