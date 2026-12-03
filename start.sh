#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_DIR"

CONDA_BASE="$(conda info --base)"
# shellcheck disable=SC1091
source "$CONDA_BASE/etc/profile.d/conda.sh"
conda activate ai_agent

if [[ ! -f data/mail_state.json ]]; then
  python mcp/send_to_inbox.py --reset >/dev/null
fi

python mcp/server.py &
MAIL_PID=$!

cleanup() {
  kill "$MAIL_PID" 2>/dev/null || true
}
trap cleanup EXIT INT TERM

MAIL_READY=false
for _ in {1..40}; do
  if curl -s -o /dev/null http://127.0.0.1:5002/mcp; then
    MAIL_READY=true
    break
  fi
  sleep 0.25
done

if [[ "$MAIL_READY" != "true" ]] || ! kill -0 "$MAIL_PID" 2>/dev/null; then
  echo "Mock mail MCP failed to start" >&2
  exit 1
fi

langgraph dev --host 127.0.0.1 --port 2024 --no-browser
