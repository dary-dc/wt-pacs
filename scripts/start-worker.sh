#!/usr/bin/env bash
# Fires the queue worker once per ready row and waits for its claim: docs/worker-start.md §Guards.
# Never retries a request: a request that failed may still have started a session.
set -euo pipefail
: "${ROUTINE_ID:?}" "${ROUTINE_TOKEN:?}"
ROWS=${ROWS-} RUNNING=${RUNNING-}
MAX_RUNNING=8  # docs/worker-start.md §What runs
POLLS=20 POLL_SECONDS=30  # 10 minutes for a claim

[[ $ROUTINE_ID =~ ^trig_[A-Za-z0-9]+$ ]] || { echo "ROUTINE_ID is not a task id" >&2; exit 2; }
[[ $RUNNING =~ ^[0-9]+$ ]] || { echo "running count unread: starting nothing" >&2; exit 2; }

claimed() {
  local status heartbeat age
  git fetch -q --depth=1 origin claude/work-ledger || { echo "ledger fetch failed: $1 taken as claimed" >&2; return 0; }
  status=$(git show "FETCH_HEAD:docs/queue/$1.md" 2>/dev/null) || return 1
  grep -qiE '^state: *started' <<<"$status" || return 0
  heartbeat=$(grep -m1 -oE '^heartbeat: *[0-9]{4}-[0-9]{2}-[0-9]{2}[ T][0-9]{2}:[0-9]{2}' <<<"$status" \
    | grep -oE '[0-9]{4}-[0-9]{2}-[0-9]{2}[ T][0-9]{2}:[0-9]{2}' | tr T ' ') || return 1
  age=$(( $(date -u +%s) - $(date -u -d "$heartbeat UTC" +%s) ))
  (( age < 3600 ))
}

fire() {
  local code
  code=$(curl -sS -o /dev/null -w '%{http_code}' --max-time 60 -X POST \
    "https://api.anthropic.com/v1/claude_code/routines/$ROUTINE_ID/fire" \
    -H @<(printf 'Authorization: Bearer %s\n' "$ROUTINE_TOKEN") \
    -H "anthropic-version: 2023-06-01" -H "anthropic-beta: experimental-cc-routine-2026-04-01" \
    -H "Content-Type: application/json" -d "{\"text\": \"$1\"}") || true
  echo "$(date -u +%FT%TZ) fired $1: HTTP ${code:-none}"
  [[ $code == 2?? ]]
}

wait_claim() {
  local i
  for (( i = 0; i < POLLS; i++ )); do
    claimed "$1" && { echo "$1 claimed"; return 0; }
    sleep "$POLL_SECONDS"
  done
  echo "$1 not claimed in $(( POLLS * POLL_SECONDS / 60 )) minutes"
  return 1
}

read -ra rows <<<"$ROWS"
slots=$(( MAX_RUNNING - RUNNING ))
for row in "${rows[@]}"; do
  (( slots > 0 )) || { echo "$MAX_RUNNING rows running: $row waits"; break; }
  [[ $row =~ ^[A-Z][A-Z0-9-]+$ ]] || { echo "not a row name, skipped: ${row:0:40}"; continue; }
  claimed "$row" && { echo "$row already claimed"; continue; }
  if ! fire "$row"; then
    wait_claim "$row" || { fire "$row" || true; wait_claim "$row" || true; }
  else
    wait_claim "$row" || true
  fi
  slots=$(( slots - 1 ))
done
