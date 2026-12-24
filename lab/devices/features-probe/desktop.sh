#!/usr/bin/env bash
# The control on the runner's own Chrome, one profile kept across its relaunch, with serve.py and wt_server.py
# listening on 127.0.0.1: desktop.sh CHROME OUT_DIR HASH
set -euo pipefail
CHROME=$1 OUT=$2 HASH=$3
ROUNDS="${ROUNDS:-3}"
HOST=https://127.0.0.1:8443
hash=$(python3 -I -c 'import sys, urllib.parse; print(urllib.parse.quote(sys.argv[1], safe=""))' "$HASH")
for round in $(seq "$ROUNDS"); do
  token="chrome-desktop-$round" profile="$OUT/profile-$round"
  for phase in write read; do
    "$CHROME" --headless=new --no-first-run --user-data-dir="$profile" --ignore-certificate-errors \
      "$HOST/coop/features.html?route=chrome-desktop&round=$round&token=$token&report=$HOST&wt=https://127.0.0.1:8444/wt&hash=$hash&phase=$phase" \
      >/dev/null 2>&1 &
    pid=$! answer=timeout
    for _ in $(seq 240); do
      if python3 -I "$(dirname "$0")/has_row.py" "$OUT/rows.jsonl" "$token" "$phase"; then answer=row; break; fi
      sleep 1
    done
    [[ $phase == write ]] && sleep "${SETTLE_S:-30}"
    kill "$pid"; wait "$pid" || true
    echo "chrome-desktop round $round $phase: $answer"
  done
done
