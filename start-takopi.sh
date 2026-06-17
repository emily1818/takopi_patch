#!/usr/bin/env bash
# Auto-start the Pixel Agents (Takopi) standalone server on port 3100.
# Idempotent: if the server already answers on /api/health, do nothing.
# Invoked from a Claude Code SessionStart hook.

PORT=3100
CLI="/home1/jh991219/pixel-agents/dist/cli.js"
LOG="$HOME/.pixel-agents/server.log"

# Already running? (health check, no auth required)
if curl -fsS -m 2 "http://127.0.0.1:${PORT}/api/health" >/dev/null 2>&1; then
  exit 0
fi

# Not running — start it detached so it outlives this hook process.
[ -f "$CLI" ] || exit 0
nohup node "$CLI" --port "$PORT" >>"$LOG" 2>&1 &
disown 2>/dev/null || true

# Wait (up to ~8s) until the server answers, so the event hook that runs
# right after this finds a live server.json instead of racing the boot.
curl -fsS --retry 8 --retry-delay 1 --retry-connrefused -m 1 \
  "http://127.0.0.1:${PORT}/api/health" >/dev/null 2>&1 || true
exit 0
