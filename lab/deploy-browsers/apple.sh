#!/usr/bin/env bash
# Both commits served on this macOS runner, then the visits in a seeded order: the desktop browsers by their WebDriver
# (`apple.sh desktop`), or Safari on the iOS simulator at the two newest runtimes (`apple.sh ios`). Writes $OUT.
# docs/queue/DEPLOY-BROWSERS/page.md on claude/work-ledger
#
#   OUT=dir PAIR=dir CANDIDATE=tree BEFORE=tree lab/deploy-browsers/apple.sh desktop|ios [ROUNDS]
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
WHAT=$1 ROUNDS=${2:-2} SEED=20261226
mkdir -p "$OUT/tls"
OPENSSL=openssl
command -v brew >/dev/null && [[ -x "$(brew --prefix openssl@3 2>/dev/null)/bin/openssl" ]] && OPENSSL="$(brew --prefix openssl@3)/bin/openssl"
T="$OUT/tls"
"$OPENSSL" ecparam -name prime256v1 -genkey -noout | "$OPENSSL" pkcs8 -topk8 -nocrypt -out "$T/ca.key"
"$OPENSSL" req -x509 -new -key "$T/ca.key" -sha256 -days 10 -subj "/CN=visits root" -out "$T/ca.pem" \
  -extensions v3_ca -config <(printf '[req]\ndistinguished_name=dn\n[dn]\n[v3_ca]\nbasicConstraints=critical,CA:TRUE\nkeyUsage=critical,keyCertSign,cRLSign\nsubjectKeyIdentifier=hash\n')
"$OPENSSL" ecparam -name prime256v1 -genkey -noout | "$OPENSSL" pkcs8 -topk8 -nocrypt -out "$T/leaf.key"
"$OPENSSL" req -new -key "$T/leaf.key" -subj "/CN=localhost" -out "$T/leaf.csr"
"$OPENSSL" x509 -req -in "$T/leaf.csr" -CA "$T/ca.pem" -CAkey "$T/ca.key" -CAcreateserial -sha256 -days 10 -out "$T/leaf.pem" \
  -extfile <(printf "basicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature\nextendedKeyUsage=serverAuth\nsubjectAltName=IP:127.0.0.1,DNS:localhost\n")
sudo security add-trusted-cert -d -r trustRoot -k /Library/Keychains/System.keychain "$T/ca.pem"
SPKI=$("$OPENSSL" x509 -in "$T/leaf.pem" -pubkey -noout | "$OPENSSL" pkey -pubin -outform der | "$OPENSSL" dgst -sha256 -binary | base64)
export SPKI

sudo pfctl -q -f "$HERE/pass.conf"
sudo pfctl -e 2>&1 | tail -1 || true
"$HERE/serve.sh" "$CANDIDATE" "$PAIR" "$OUT/candidate" 4433 8765 127.0.0.1 "$T/leaf.pem" "$T/leaf.key" --congestion bbr-bound
"$HERE/serve.sh" "$BEFORE" "$PAIR" "$OUT/before" 4443 8775 127.0.0.1 "$T/leaf.pem" "$T/leaf.key"
trap 'kill $(cat "$OUT"/*/pids) 2>/dev/null || true; sudo pfctl -q -f "$HERE/pass.conf" || true' EXIT
DROP="sudo pfctl -q -F states -f $HERE/drop.conf"
RESTORE="sudo pfctl -q -F states -f $HERE/pass.conf"

{
  sw_vers
  echo "Safari $(defaults read /Applications/Safari.app/Contents/Info CFBundleShortVersionString)"
  echo "Chrome $(defaults read '/Applications/Google Chrome.app/Contents/Info' CFBundleShortVersionString 2>/dev/null || echo none)"
  echo "Firefox $(defaults read /Applications/Firefox.app/Contents/Info CFBundleShortVersionString 2>/dev/null || echo none)"
  echo "candidate $(git -C "$CANDIDATE" rev-parse HEAD)"
  echo "the page and server as at 8f4e57e66: $(git -C "$CANDIDATE" diff --quiet 8f4e57e668ca0df49b94e4e713a934fa57bd5bd0 HEAD -- client server scripts deploy && echo yes || echo NO)"
  echo "before $(git -C "$BEFORE" rev-parse HEAD)"
  echo "banners: $(grep -h "^transport=" "$OUT"/candidate/server.log "$OUT"/before/server.log | tr "\n" " " || true)"
  uname -m
} | tee "$OUT/where.txt"

# One visit: ARM (candidate|before), the driver, the page's port offset (1: the leaf pinned by hash, for Chrome), the round.
visit() {
  local arm=$1 driver=$2 offset=$3 round=$4 base=8765 flags=()
  [[ $arm == before ]] && base=8775
  [[ $arm == candidate ]] && flags=(--candidate --kept "cat $OUT/$arm/reports/* 2>/dev/null | wc -l")
  timeout 1200 python3 "$HERE/reader.py" --arm "$arm-${LABEL:-${driver#*:}}" --round "$round" --driver "$driver" \
    --page "http://127.0.0.1:$((base + offset))" --ws-page "http://127.0.0.1:$((base + 2))" \
    --drop "$DROP" --restore "$RESTORE" --lab --out "$OUT/rows.jsonl" ${flags[@]+"${flags[@]}"} || echo "visit exited $?"
  bash -c "$RESTORE"
}

order() {  # the units, one a line, in the seeded order
  python3 -I -c 'import random, sys; u = sys.argv[3:]; r = [f"{x} {k}" for k in range(int(sys.argv[2])) for x in u]
random.Random(int(sys.argv[1])).shuffle(r); print("\n".join(r))' "$SEED" "$ROUNDS" "$@"
}

if [[ $WHAT == desktop ]]; then
  sudo safaridriver --enable
  safaridriver -p 4445 > "$OUT/safaridriver.log" 2>&1 &
  "$CHROMEWEBDRIVER/chromedriver" --port=4444 > "$OUT/chromedriver.log" 2>&1 &
  "$GECKOWEBDRIVER/geckodriver" --port 4446 > "$OUT/geckodriver.log" 2>&1 &
  sleep 3
  order candidate:chrome before:chrome candidate:firefox before:firefox candidate:safari before:safari > "$OUT/order.txt"
  while read -r -u 3 unit round; do
    arm=${unit%%:*} browser=${unit#*:}
    visit "$arm" "webdriver:$browser" "$([[ $browser == chrome ]] && echo 1 || echo 0)" "$round"
  done 3< "$OUT/order.txt"
  exit 0
fi

# iOS: the two newest iOS runtimes, a new iPhone on each, the root trusted, Safari's inspector through the proxy.
xcrun simctl list runtimes -j > "$OUT/runtimes.json"
python3 -I - "$OUT/runtimes.json" > "$OUT/two-runtimes.txt" <<'PY'
import json, re, sys
rs = [r for r in json.load(open(sys.argv[1]))["runtimes"] if r["platform"] == "iOS" and r["isAvailable"]]
rs.sort(key=lambda r: [int(x) for x in r["version"].split(".")])
for r in rs[-2:]:
    # The newest plain iPhone by its number: the list is not in release order.
    phones = sorted((d for d in r["supportedDeviceTypes"] if re.fullmatch(r"iPhone \d+", d["name"])), key=lambda d: int(d["name"].split()[1]))
    print(r["identifier"], r["version"], phones[-1]["identifier"], r["runtimeRoot"])
PY
cat "$OUT/two-runtimes.txt"
while read -r -u 3 runtime version phone root; do
  device=$(xcrun simctl create "visits-$version" "$phone" "$runtime")
  xcrun simctl boot "$device"
  xcrun simctl bootstatus "$device" -b > /dev/null
  xcrun simctl keychain "$device" add-root-cert "$T/ca.pem"
  safari=$(plutil -extract CFBundleShortVersionString raw "$root/Applications/MobileSafari.app/Info.plist" 2>/dev/null || echo "?")
  echo "iOS $version: $phone, Safari $safari, device $device" | tee -a "$OUT/where.txt"
  socket=$(xcrun simctl spawn "$device" launchctl getenv RWI_LISTEN_SOCKET || true)
  [[ -n $socket ]] || socket=$(find /private/tmp /private/var/folders -name com.apple.webinspectord_sim.socket 2>/dev/null | head -1)
  echo "inspector socket: ${socket:-none}" | tee -a "$OUT/where.txt"
  ios_webkit_debug_proxy -s "unix:$socket" -F > "$OUT/proxy-$version.log" 2>&1 &
  proxy=$!
  for _ in $(seq 30); do curl -sf http://127.0.0.1:9221/json > "$OUT/proxy-devices-$version.json" && break; sleep 1; done
  cat "$OUT/proxy-devices-$version.json" || true
  order candidate before > "$OUT/order-$version.txt"
  while read -r -u 4 arm round; do
    LABEL="ios-$version" IOS_SAFARI="$safari (iOS $version)" visit "$arm" "webkit:$device" 0 "$round"
  done 4< "$OUT/order-$version.txt"
  kill $proxy || true
  wait $proxy 2>/dev/null || true
  xcrun simctl shutdown "$device" || true
  xcrun simctl delete "$device" || true
done 3< "$OUT/two-runtimes.txt"
