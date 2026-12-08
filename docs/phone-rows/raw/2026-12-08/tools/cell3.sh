#!/usr/bin/env bash
# Cell 3, the cold read (cache-options.md §7.5), rounds K..6: write, force-stop, then read and flash in the parity's order
# (even rounds read before the flash, odd after). Stops loudly on a missing row (WAIT s) or a page that fails.
set -uo pipefail
R=$HOME/phone-round-2026-12; C=$R/rows/cold-read; T=$(cat $C/.token); A=/home/dardev/opt/platform-tools/adb; WAIT=${WAIT:-240}; LOG=$R/logs/collector-coldread.log
export ANDROID_SERIAL=${ANDROID_SERIAL:-192.168.1.2:5555}
page() { N0=$(wc -l < "$LOG"); $A shell am start -a android.intent.action.VIEW -d "\"http://localhost:8443/lab/devices/coldread.html?$1&t=$T\"" com.android.chrome >/dev/null; }
rows() { cat "$C"/rows-*.jsonl 2>/dev/null | grep -c "\"run\": \"coldread\", \"phase\": \"$1\", \"key\": \"$2\""; }
await() {  # PHASE KEY: waits for that row; exits 5 when it does not come
  local t0=$SECONDS; until [ "$(rows "$1" "$2")" -ge 1 ]; do
    tail -n +$((N0 + 1)) "$LOG" | grep -q " 403" && { echo "$(date -u +%T) STOP: the host refused a request (403) during $1 $2"; exit 7; }
    [ $((SECONDS - t0)) -gt "$WAIT" ] && { echo "$(date -u +%T) STOP: no $1 row for $2 in $WAIT s"; exit 5; }; sleep 2; done
  echo "$(date -u +%T) $1 $2 done ($((SECONDS - t0)) s)"; }
flash() {  # K
  for f in a b; do echo "== round $1 file $f $(date -u +%FT%TZ)"; $A shell "cd /data/local/tmp && dd if=/dev/urandom of=cold-$f bs=1048576 count=17 oflag=direct 2>&1 && dd if=cold-$f of=/dev/null bs=1048576 iflag=direct 2>&1; rm cold-$f"; done >> "$C/flash.txt"
  echo "$(date -u +%T) flash round $1: $(grep -A99 "== round $1 file a" "$C/flash.txt" | grep -c 'bytes') dd lines"; }
fresh() {  # Chrome after a force-stop: about:blank, then the token cookie over DevTools (the kit's cookie is per session)
  $A shell am start -a android.intent.action.VIEW -d about:blank com.android.chrome >/dev/null; sleep 3
  $A forward tcp:9222 localabstract:chrome_devtools_remote >/dev/null
  $R/in.sh $R "node $R/cdp-cookie.mjs 8443 $T" | grep -q "cookie set" || { echo "$(date -u +%T) STOP: the cookie was not set"; exit 6; }; }
read_() { fresh; page "phase=read&key=c$1&round=$1"; await read "c$1"; }
for K in $(seq "${1:-1}" 6); do
  echo "$(date -u +%T) round $K, battery $($A shell dumpsys battery | awk '/temperature/{print $2/10; exit}') °C" | tee -a "$C/session.txt"
  page "phase=write&key=c$K&frames=48"; await write "c$K"
  $A shell am force-stop com.android.chrome
  if (( K % 2 == 0 )); then read_ $K; flash $K; else flash $K; read_ $K; fi
done
echo "$(date -u +%T) all rounds done"
