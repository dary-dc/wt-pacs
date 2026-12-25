#!/usr/bin/env bash
# The viewer's page with slider-probe.js added, §Protocol 4's series packed, the certificates: page.sh REPO OUT
# docs/app/evidence/features-by-route/probe.md §Protocol 6. Writes OUT/page, OUT/series.sbnd, OUT/certs.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO=$1 OUT=$2
FRAMES=80
P="$OUT/page"
"$REPO/lab/devices/features-probe/certs.sh" "$OUT/certs"
hash=$(openssl x509 -in "$OUT/certs/leaf.pem" -outform der | openssl dgst -sha256 -hex | sed 's/.*= //')
mkdir -p "$P/lab/devices/slider-probe" "$P/series" "$P/wt" "$OUT/frames"
cp -R "$REPO/client" "$P/" && find "$P/client" -name node_modules -prune -exec rm -rf {} +
cp "$HERE/slider-probe.js" "$P/lab/devices/slider-probe/"
sed -i 's#</body>#<script type="module" src="/lab/devices/slider-probe/slider-probe.js"></script></body>#' "$P/client/viewer/index.html"
grep -q slider-probe.js "$P/client/viewer/index.html"
digest="$(cat "$REPO/client/contract/frames/grey-16.xxh3")"
for i in $(seq -f %03g 0 $((FRAMES - 1))); do cp "$REPO/client/contract/frames/grey-16.j2c" "$OUT/frames/$i.htj2k"; done
python3 -I - "$P/series/metadata" "$FRAMES" "$digest" <<'PY'
import json, sys
out, n, d = sys.argv[1], int(sys.argv[2]), sys.argv[3]
json.dump({"frameCount": n, "codec": "htj2k", "photometric": "MONOCHROME2", "modality": "OT",
           "window": {"center": [30000], "width": [60000], "function": "LINEAR"},
           "digests": {"algorithm": "xxh3-64", "frames": [d] * n}}, open(out, "w"))
PY
"$REPO/target/release/pack-series" --metadata "$P/series/metadata" --frames "$OUT/frames" --output "$OUT/series.sbnd"
echo "{\"wt_url\": \"https://10.0.2.2:4433/\", \"cert_sha256\": \"$hash\", \"client\": \"ts\"}" >"$P/wt/dev-transport.json"
