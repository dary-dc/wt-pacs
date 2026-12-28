#!/usr/bin/env bash
# One commit's page and server for reader.py, from its own tree: the pair packed by its own pack-series, three series
# roots by its own scripts/series-root.sh (PAGE plain, PAGE+1 the leaf pinned by hash for Chrome, PAGE+2 a WebTransport
# port that answers nothing, so the page goes to the WebSocket), its own series-server and server/dev-server.py.
# docs/queue/DEPLOY-BROWSERS/page.md on claude/work-ledger
#
#   serve.sh TREE PAIR OUT PORT PAGE ADDR CERT KEY [FLAG...]    TREE built (target/release, the TS client); PAIR as pair.sh
#   wrote it; each FLAG goes to series-server
set -euo pipefail
TREE="$(cd "$1" && pwd)" PAIR="$(cd "$2" && pwd)" OUT="$3" PORT=$4 PAGE=$5 ADDR=$6 CERT=$7 KEY=$8
shift 8
DEAD=$((PORT + 6))
BIN="$TREE/target/release"
mkdir -p "$OUT/studies" "$OUT/reports"
OUT="$(cd "$OUT" && pwd)"
"$BIN/pack-series" --metadata "$PAIR/exact.metadata.json" --frames "$PAIR/frames" --output "$OUT/studies/exact.sbnd" >/dev/null
"$BIN/pack-series" --metadata "$PAIR/view.metadata.json" --frames "$PAIR/view-frames" --output "$OUT/studies/view.sbnd" >/dev/null
cp "$PAIR/exact.metadata.json" "$PAIR/view.metadata.json" "$OUT/studies/"
HASH=$(openssl x509 -in "$CERT" -outform der | openssl dgst -sha256 -hex | sed 's/.*= //')
REPORTS=() REPORTS_URL=""
# The deployed commit keeps no visit reports: its server has no --reports.
if "$BIN/series-server" --help 2>&1 | grep -q -- --reports; then
  REPORTS=(--reports "$OUT/reports") REPORTS_URL="https://$ADDR:$PORT/visit-report"
fi
sh "$TREE/scripts/series-root.sh" "$OUT/studies" "$OUT/plain" "https://$ADDR:$PORT" "" ts "wss://$ADDR:$PORT" $REPORTS_URL
sh "$TREE/scripts/series-root.sh" "$OUT/studies" "$OUT/hash" "https://$ADDR:$PORT" "$HASH" ts "wss://$ADDR:$PORT" $REPORTS_URL
sh "$TREE/scripts/series-root.sh" "$OUT/studies" "$OUT/ws" "https://$ADDR:$DEAD" "" ts "wss://$ADDR:$PORT" $REPORTS_URL
"$BIN/series-server" --root "$OUT/plain/root" --port "$PORT" --bind 0.0.0.0 --websocket --cert-pem "$CERT" --key-pem "$KEY" \
  --allow-origin "http://127.0.0.1:$PAGE" --allow-origin "http://127.0.0.1:$((PAGE + 1))" --allow-origin "http://127.0.0.1:$((PAGE + 2))" \
  ${REPORTS[@]+"${REPORTS[@]}"} "$@" >"$OUT/server.log" 2>&1 &
echo $! >"$OUT/pids"
for k in 0 1 2; do
  root=("$OUT/plain" "$OUT/hash" "$OUT/ws")
  python3 "$TREE/server/dev-server.py" --port $((PAGE + k)) --series-dir "${root[$k]}" >"$OUT/page-$k.log" 2>&1 &
  echo $! >>"$OUT/pids"
done
for k in 0 1 2; do
  for _ in $(seq 60); do curl -sf -o /dev/null "http://127.0.0.1:$((PAGE + k))/?series=view" && break; sleep 1; done
done
echo "serve: $(git -C "$TREE" rev-parse HEAD) on $PORT, pages $PAGE-$((PAGE + 2)), reports ${REPORTS_URL:-none}"
