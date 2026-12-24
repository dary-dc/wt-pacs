#!/usr/bin/env bash
# viewer_cells.py's dry run on one host: desktop Chromium over DevTools against server/dev-server.py, the web image's
# static shape, serving a 20-frame synthetic pair (a monochrome AV1 view coded by ffmpeg's libaom, its exact series
# by OpenJPH, its level series), as one series and as a host of several. Every server keeps visit reports and its
# transport file names them, so the page offers them, and the run fails if one arrives. It checks the driver and its rows, and times nothing. README.md §The viewer's cells.
#
#   lab/phone/viewer_cells_dry.sh [out-dir] [viewer_cells.py args...]   OJPH_COMPRESS=path to OpenJPH's ojph_compress
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
OUT="${1:-$(mktemp -d)}"
shift || true
mkdir -p "$OUT"
OJPH="${OJPH_COMPRESS:-ingest/.build/openjph/bin/ojph_compress}"
[[ -x "$OJPH" ]] || { echo "no $OJPH: ingest/tools.sh builds it, or set OJPH_COMPRESS" >&2; exit 1; }
[[ -f client/transport/ts/dist/ws-session.js ]] || { echo "no ws-session.js: bash client/transport/ts/build.sh" >&2; exit 1; }
T="$(mktemp -d)"
PIDS=()
cleanup() {
  for p in "${PIDS[@]:-}"; do kill "$p" 2>/dev/null || true; done
  rm -rf "$T"
}
trap cleanup EXIT
trap "exit 143" TERM INT

cargo build -q --release -p series-server -p pack-series
PACK=target/release/pack-series
mkdir -p "$T/raw" "$T/frames" "$T/view"
python3 - "$T" <<'PY'
import pathlib, sys
t = pathlib.Path(sys.argv[1])
for i in range(20):
    px = bytes((x * 2 + y * 3 + i * 11) % 256 for y in range(70) for x in range(90))
    (t / "raw" / f"{i:03d}.pgm").write_bytes(b"P5\n90 70\n255\n" + px)
    (t / "raw" / f"{i:03d}.bin").write_bytes(px)
PY
for i in $(seq -f %03g 0 19); do
  "$OJPH" -i "$T/raw/$i.pgm" -o "$T/frames/$i.htj2k" -reversible true > /dev/null
done
# The view: the same samples coded by libaom as monochrome, groups of 8 with no hidden frame, each temporal unit as the
# store holds a view's frame (docs/av1/payload-format.md §Payload, grey 8-bit, one frame).
cat "$T"/raw/*.bin > "$T/all.raw"
ffmpeg -v error -y -f rawvideo -pix_fmt gray -s 90x70 -r 25 -i "$T/all.raw" -c:v libaom-av1 -pix_fmt gray -cpu-used 8 -crf 20 \
  -g 8 -keyint_min 8 -lag-in-frames 0 -f obu "$T/view.obu"
python3 - "$T" <<'PY'
import pathlib, struct, sys
t = pathlib.Path(sys.argv[1])
b = (t / "view.obu").read_bytes()
starts, i = [], 0
while i < len(b):
    obu_type, j = (b[i] >> 3) & 15, i + 1 + ((b[i] >> 2) & 1)
    size = shift = 0
    while True:
        size, j, shift = size | (b[j] & 0x7F) << shift, j + 1, shift + 7
        if not b[j - 1] & 0x80:
            break
    starts += [i] if obu_type == 2 else []
    i = j + size
for k, (a, z) in enumerate(zip(starts, starts[1:] + [len(b)])):
    (t / "view" / f"{k:03d}.av1").write_bytes(struct.pack("<BBBBB3xII", 1, 8, 8, 0, 0, 0, 1) + struct.pack("<I", z - a) + b[a:z])
PY
# Each frame's digest as docs/FIXTURES.md §Frame digests takes it: XXH3-64 of its 8-bit samples, by the client's own build.
node --input-type=module - "$T" > "$T/digests.json" <<'JS'
import { readFileSync } from "node:fs";
const { instance } = await WebAssembly.instantiate(readFileSync("client/decode/wasm/built/xxh3/xxh3.wasm"));
const x = instance.exports, at = x.buffer();
const digest = (b) => {
  x.init();
  for (let o = 0; o < b.length; o += 16384) (new Uint8Array(x.memory.buffer, at, 16384).set(b.subarray(o, o + 16384)), x.update(Math.min(16384, b.length - o)));
  return BigInt.asUintN(64, x.digest()).toString(16).padStart(16, "0");
};
const t = process.argv[2];
console.log(JSON.stringify(Array.from({ length: 20 }, (_, i) => digest(new Uint8Array(readFileSync(`${t}/raw/${String(i).padStart(3, "0")}.bin`))))));
JS
python3 - "$T" <<'PY'
import json, sys
t = sys.argv[1]
exact = {"frameCount": 20, "codec": "htj2k", "width": 90, "height": 70, "bitsStored": 8, "signed": False, "photometric": "MONOCHROME2",
         "sourceFingerprint": "0123456789abcdef", "window": {"center": [128], "width": [256], "function": "LINEAR"},
         "digests": {"algorithm": "xxh3-64", "frames": json.load(open(f"{t}/digests.json"))}}
view = {k: v for k, v in exact.items() if k != "digests"} | {"codec": "av1", "lossy": {"q": 8, "g": 8, "depth": 8}, "exactSeries": "dry"}
json.dump(exact, open(f"{t}/dry.json", "w"))
json.dump(view, open(f"{t}/view.json", "w"))
PY
"$PACK" --metadata "$T/dry.json" --frames "$T/frames" --output "$T/dry.sbnd" > /dev/null
"$PACK" --metadata "$T/view.json" --frames "$T/view" --output "$T/view.sbnd" > /dev/null
node scripts/level-series.mjs "$T/frames" "$T/dry.json" "$T/dry-level" --pack "$PACK" > /dev/null

openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout "$T/key.pem" -out "$T/cert.pem" -days 2 -nodes \
  -subj '/CN=localhost' -addext 'subjectAltName=DNS:localhost,IP:127.0.0.1' 2>/dev/null
HASH=$(openssl x509 -in "$T/cert.pem" -outform DER | openssl dgst -sha256 | awk '{print $2}')
PORT=$((30000 + RANDOM % 5000))
mkdir -p "$OUT/reports"
for s in view dry dry-level; do
  target/release/series-server --port "$PORT" --bind 127.0.0.1 --series "$T/$s.sbnd" --cert-pem "$T/cert.pem" --key-pem "$T/key.pem" \
    --websocket --reports "$OUT/reports" > "$OUT/server-$s.log" 2>&1 &
  PIDS+=("$!")
  echo "{\"wt_url\": \"https://127.0.0.1:$PORT/\", \"cert_sha256\": \"$HASH\", \"reports_url\": \"https://127.0.0.1:$PORT/visit-report\"}" \
    > "$T/$s-transport.json"
  PORT=$((PORT + 1))
done
HTTP=$((35000 + RANDOM % 5000)) SEVERAL=$((35000 + RANDOM % 5000)) DT=$((40000 + RANDOM % 5000))
python3 server/dev-server.py --port "$HTTP" --metadata "$T/view.json" --transport "$T/view-transport.json" \
  --exact-metadata "$T/dry.json" --exact-transport "$T/dry-transport.json" \
  --level-metadata "$T/dry-level.metadata.json" --level-transport "$T/dry-level-transport.json" > "$OUT/http.log" 2>&1 &
PIDS+=("$!")
# The same pair as series-root.sh lays out several series, as deploy's EVERY_SERIES serves them.
for s in view dry dry-level; do
  mkdir -p "$T/several/$s"
  cp "$T/$s-transport.json" "$T/several/$s/dev-transport.json"
done
cp "$T/view.json" "$T/several/view/metadata.json"
cp "$T/dry.json" "$T/several/dry/metadata.json"
cp "$T/dry-level.metadata.json" "$T/several/dry-level/metadata.json"
echo '["view"]' > "$T/several/index.json"
python3 server/dev-server.py --port "$SEVERAL" --series-dir "$T/several" > "$OUT/http-several.log" 2>&1 &
PIDS+=("$!")
CHROME="${CHROME_PATH:-$(NODE_PATH="${NODE_PATH:-$(npm root -g)}" node -e "console.log(require('playwright').chromium.executablePath())")}"
# The WebSocket arm cannot pin the certificate by hash, as a phone trusts the host's own.
"$CHROME" --headless=new --no-sandbox --remote-debugging-port="$DT" --user-data-dir="$T/profile" --ignore-certificate-errors \
  --disable-background-timer-throttling --disable-renderer-backgrounding about:blank > "$OUT/chrome.log" 2>&1 &
PIDS+=("$!")
for _ in $(seq 1 50); do
  curl -fs "http://127.0.0.1:$DT/json/version" >/dev/null && curl -fs "http://127.0.0.1:$HTTP/series/metadata" >/dev/null &&
    curl -fs "http://127.0.0.1:$SEVERAL/series/index.json" >/dev/null && break
  sleep 0.2
done

[[ $# -gt 0 ]] || set -- --pairs 2
DRIVE=(python3 lab/phone/viewer_cells.py --desktop --port "$DT")
"${DRIVE[@]}" --origin "local=http://127.0.0.1:$HTTP" --out "$OUT/rows.jsonl" "$@"
"${DRIVE[@]}" --read "$OUT/rows.jsonl" | tee "$OUT/read.txt"
if "${DRIVE[@]}" --origin "several=http://127.0.0.1:$SEVERAL" --out "$OUT/rows-several-no-series.jsonl" --cells T --pairs 1 \
  > "$OUT/several-no-series.txt" 2>&1; then
  echo "FAIL: a host of several series was not refused without --series" >&2; exit 1
fi
grep -q "refused: .*--series" "$OUT/several-no-series.txt" || { cat "$OUT/several-no-series.txt" >&2; exit 1; }
"${DRIVE[@]}" --origin "several=http://127.0.0.1:$SEVERAL" --series view --out "$OUT/rows-several.jsonl" "$@"
"${DRIVE[@]}" --read "$OUT/rows-several.jsonl" | tee "$OUT/read-several.txt"
! compgen -G "$OUT/reports/visits-*.log" > /dev/null || { echo "FAIL: a visit report was sent: $OUT/reports" >&2; exit 1; }
echo "no visit report sent, both hosts offering them"
