#!/usr/bin/env bash
# Claims of scripts/start-worker.sh, run against stand-ins for git, curl and sleep: no network, no token.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir -p "$work/bin"

cat >"$work/bin/git" <<'EOF'
#!/usr/bin/env bash
[[ $1 == fetch ]] && exit "${FETCH_EXIT:-0}"
f="$STATUS_DIR/${2#FETCH_HEAD:docs/queue/}"
[[ -f $f ]] && cat "$f"
EOF
cat >"$work/bin/curl" <<'EOF'
#!/usr/bin/env bash
printf '%s\n' "$*" >>"$CURL_ARGS"
n=$(( $(wc -l <"$CURL_ARGS") ))
code=$(sed -n "${n}p" "$CODES"); code=${code:-200}
[[ $code == timeout ]] && { printf '000'; exit 28; }
printf '%s' "$code"
EOF
cat >"$work/bin/sleep" <<'EOF'
#!/usr/bin/env bash
[[ -n ${CLAIM_ON_SLEEP:-} ]] && printf 'state: started\nheartbeat: %s\n' "$(date -u +%FT%H:%MZ)" >"$STATUS_DIR/$CLAIM_ON_SLEEP.md"
exit 0
EOF
chmod +x "$work/bin/"*

fails=0
# run <name> <ROWS> <RUNNING> <codes, comma-separated> <row claimed on first sleep, or ''> <expected fired rows, space-separated>
run() {
  local name=$1 rows=$2 running=$3 codes=$4 claim=$5 want=$6 got
  export STATUS_DIR=$work/status/$name CURL_ARGS=$work/$name.args CODES=$work/$name.codes CLAIM_ON_SLEEP=$claim
  mkdir -p "$STATUS_DIR"; : >"$CURL_ARGS"; tr , '\n' <<<"$codes" >"$CODES"
  [[ -n ${SETUP:-} ]] && eval "$SETUP"
  PATH="$work/bin:$PATH" ROWS=$rows RUNNING=$running ROUTINE_ID=trig_TEST ROUTINE_TOKEN=secret-token-value \
    bash "$here/start-worker.sh" >"$work/$name.out" 2>&1 || true
  got=$(grep -oE '"text": "[^"]*"' "$CURL_ARGS" | cut -d'"' -f4 | xargs || true)
  if [[ $got == "$want" ]]; then echo "ok   $name"; else echo "FAIL $name: fired '$got', want '$want'"; fails=$((fails + 1)); fi
}
fresh() { printf 'state: started\nheartbeat: %s\n' "$(date -u +%FT%H:%MZ)" >"$STATUS_DIR/$1.md"; }
finished() { printf 'state: done\n' >"$STATUS_DIR/$1.md"; }
stale() { printf 'state: started\nheartbeat: 2026-01-01T00:00Z\n' >"$STATUS_DIR/$1.md"; }

## Claims, one per run, are listed in docs/worker-start.md §Checks.
run two-ready "ROW-A ROW-B" 0 "" ROW-A "ROW-A ROW-B"
run one-slot "ROW-A ROW-B" 1 "" ROW-A "ROW-A"
run no-slot "ROW-A ROW-B" 2 "" "" ""
run running-unread "ROW-A" "x" "" "" ""
run names "a;b row -X ROW\$(id) * ROW-A ROW_B" 0 "" "" "ROW-A"
run fail-then-claim "ROW-A" 0 "500" ROW-A "ROW-A"
run fail-no-claim "ROW-A" 0 "500,500" "" "ROW-A ROW-A"
run timeout-no-claim "ROW-A" 0 "timeout,timeout" "" "ROW-A ROW-A"
run ok-no-claim "ROW-A" 0 "200" "" "ROW-A"
SETUP='fresh ROW-A' run claimed-fresh "ROW-A" 0 "" "" ""
SETUP='finished ROW-A' run claimed-done "ROW-A" 0 "" "" ""
SETUP='stale ROW-A' run stalled "ROW-A" 0 "" ROW-A "ROW-A"
FETCH_EXIT=1 run fetch-failed "ROW-A ROW-B" 0 "" "" ""

if grep -q secret-token-value "$work"/*.args; then echo "FAIL token on curl's command line"; fails=$((fails + 1)); else echo "ok   token-off-argv"; fi

(( fails == 0 )) || { echo "$fails failed"; exit 1; }
