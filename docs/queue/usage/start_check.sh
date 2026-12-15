#!/usr/bin/env bash
# Fires one scheduled task three times through its API trigger: docs/queue/usage/max-account.md §2.
# One request per text, never retried: a failed request may still have started a session.
set -euo pipefail
trig=${1:?usage: ROUTINE_TOKEN=... docs/queue/usage/start_check.sh trig_...}
: "${ROUTINE_TOKEN:?set ROUTINE_TOKEN to the API token of the task, in the environment only}"
[[ $trig =~ ^trig_[A-Za-z0-9]+$ ]] || { echo "not a task id: $trig" >&2; exit 2; }
for text in TEST-ROW-A TEST-ROW-B TEST-ROW-C; do
  printf '%s %s ' "$(date -u +%FT%TZ)" "$text"
  curl -sS -X POST "https://api.anthropic.com/v1/claude_code/routines/$trig/fire" \
    -H @<(printf 'Authorization: Bearer %s\n' "$ROUTINE_TOKEN") \
    -H "anthropic-version: 2023-06-01" -H "anthropic-beta: experimental-cc-routine-2026-04-01" \
    -H "Content-Type: application/json" -d "{\"text\": \"$text\"}" -w ' HTTP %{http_code}\n'
done
