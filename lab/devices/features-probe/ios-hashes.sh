#!/usr/bin/env bash
# The product's client dialling by serverCertificateHashes alone, on a simulator without the run's CA and on one with it,
# the right hash and a wrong one, loads interleaved in a seeded order:
#   ios-hashes.sh RUNTIME   (as ios-webtransport.sh: series-server and pack-series built in target/release)
# features-by-route/probe.md §Protocol 5. Rows land in out/rows.jsonl, each simulator's trust store in out/trust-store.txt.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../../.." && pwd)"
RUNTIME=$1
OUT="${OUT:-$HERE/out}"
ROUNDS="${ROUNDS:-3}"
SEED=20261227
FRAMES=32
NET=https://probe-host.test:8443
LOCAL=http://localhost:8080
BUNDLE=net.wtpacs.iosshellprobe
BUILD="$OUT/build"
mkdir -p "$BUILD"
: >"$OUT/rows.jsonl"

"$HERE/certs.sh" "$BUILD/certs"
"$HERE/page.sh" "$BUILD/page"
b64url() { python3 -I -c 'import sys, urllib.parse; print(urllib.parse.quote(sys.argv[1], safe=""))' "$1"; }
right=$(b64url "$(cat "$BUILD/certs/hash.txt")")
wrong=$(b64url "$(printf 'features-probe: not the leaf' | openssl dgst -sha256 -binary | base64)")

python3 -I - "$BUILD/series" "$BUILD/page/series-hashes.json" "$FRAMES" <<'PY'
import hashlib, json, sys
from pathlib import Path
run, hashes_path, count = Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3])
(run / "frames").mkdir(parents=True, exist_ok=True)
hashes = []
for i in range(count):
    data = hashlib.shake_256(f"features-probe/{i}".encode()).digest(1 << 20)
    (run / "frames" / f"{i:03}.htj2k").write_bytes(data)
    hashes.append(hashlib.sha256(data).hexdigest())
(run / "metadata.json").write_text(json.dumps({"frameCount": count, "seriesLabel": "features-probe"}))
hashes_path.write_text(json.dumps(hashes))
PY
"$REPO/target/release/pack-series" --metadata "$BUILD/series/metadata.json" --frames "$BUILD/series/frames" \
  --output "$BUILD/series/series.sbnd"

source "$HERE/ios-common.sh"
build_app

python3 -I "$HERE/serve.py" "$BUILD/page" "$BUILD/certs/leaf.pem" "$BUILD/certs/leaf.key" 8443 "$OUT/rows.jsonl" &
PIDS=($!)
python3 -I "$HERE/serve.py" "$BUILD/page" - - 8080 "$OUT/rows.jsonl" &
PIDS+=($!)
"$REPO/target/release/series-server" --port 4434 --bind 0.0.0.0 --series "$BUILD/series/series.sbnd" \
  --cert-pem "$BUILD/certs/leaf.pem" --key-pem "$BUILD/certs/leaf.key" \
  --allow-origin probe://app --allow-origin "$NET" --allow-origin "$LOCAL" >"$OUT/series-server-listed.log" 2>&1 &
PIDS+=($!)
BARE= CA=
trap 'kill "${PIDS[@]}"; for d in $BARE $CA; do xcrun simctl delete "$d" || true; done' EXIT

# Every TrustStore.sqlite3 in the device's data: each table's rows, and how many hold the run's CA (DER, SHA-1 or SHA-256).
trust_store() {
  local label=$1 device=$2
  python3 -I - "$label" "$HOME/Library/Developer/CoreSimulator/Devices/$device/data" "$BUILD/certs/ca.der" <<'PY'
import hashlib, sqlite3, sys
from pathlib import Path
label, data, der = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]).read_bytes()
forms = {der, hashlib.sha1(der).digest(), hashlib.sha256(der).digest()}
forms |= {f.hex().encode() for f in list(forms)} | {f.hex().upper().encode() for f in list(forms)}
stores = sorted(data.rglob("TrustStore.sqlite3"))
found = 0
for store in stores:
    db = sqlite3.connect(f"file:{store}?mode=ro", uri=True)
    for table, sql in db.execute("select name, sql from sqlite_master where type = 'table'"):
        rows = db.execute(f'select * from "{table}"').fetchall()
        hits = sum(any((v.encode() if isinstance(v, str) else v) in forms for v in r if isinstance(v, (bytes, str))) for r in rows)
        found += hits
        print(f"{label} {store.relative_to(data)} {sql}: rows {len(rows)}, the run's CA in {hits}")
print(f"{label} stores {len(stores)}, the run's CA (SHA-1 {hashlib.sha1(der).hexdigest()}) {'present' if found else 'absent'}")
PY
}

BARE=$(boot_device "$RUNTIME" bare)
CA=$(boot_device "$RUNTIME" ca)
{ trust_store bare "$BARE"; trust_store ca "$CA"; } | tee "$OUT/trust-store.txt"
root=$(xcrun simctl list runtimes -j | python3 -I -c 'import json, sys; r = sys.argv[1]
print(next(x["runtimeRoot"] for x in json.load(sys.stdin)["runtimes"] if x["identifier"].endswith(r)))' "$RUNTIME")
for plist in System/Library/Frameworks/WebKit.framework/Info.plist System/Library/Frameworks/Network.framework/Info.plist \
  Applications/MobileSafari.app/Info.plist; do
  echo "$plist $(plutil -extract CFBundleVersion raw "$root/$plist" 2>&1)"
done | tee "$OUT/versions.txt"

url_of() {
  case $1 in
    I-app) echo "probe://app/features.html?report=$NET" ;;
    I-net) echo "$NET/features.html?report=$NET" ;;
    safari) echo "$LOCAL/features.html?report=$LOCAL" ;;
  esac
}

LOADS=()
for trust in bare ca; do for route in I-app I-net safari; do for kind in right wrong; do LOADS+=("$trust:$route:$kind"); done; done; done
for round in $(seq "$ROUNDS"); do
  for load in $(seeded_order $((SEED + round)) "${LOADS[@]}"); do
    IFS=: read -r trust route kind <<<"$load"
    device=$([[ $trust == bare ]] && echo "$BARE" || echo "$CA")
    hash=$([[ $kind == right ]] && echo "$right" || echo "$wrong")
    token="$route-$trust-$kind-$RUNTIME-$round"
    echo "load $token $(date -u +%T)" >>"$OUT/series-server-listed.log"
    launch "$device" "$route" "$(url_of "$route")&route=$route+$trust-$kind/$RUNTIME&round=$round&token=$token&hash=$hash&phase=write&cases=series&fallback=0&series=https://probe-host.test:4434/"
    echo "$token: $(WAIT_S=700 wait_row "$device" "$route" "$token" write)"
  done
done
{ trust_store bare "$BARE"; trust_store ca "$CA"; } | sed 's/^/after the loads: /' | tee -a "$OUT/trust-store.txt"
