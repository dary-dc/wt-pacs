#!/usr/bin/env bash
# panel.sh CHECKOUT: the viewer check with --metrics on a 200-frame synthetic series; prints the check's lines.
set -euo pipefail
cd "$1"
source client/contract/browser_env.sh; require_browser
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT; mkdir "$T/frames"
d="$(cat client/contract/frames/grey-16.xxh3)"; digests=""
for i in $(seq 0 199); do cp client/contract/frames/grey-16.j2c "$T/frames/$(printf %03d "$i").htj2k"; digests+="${digests:+, }\"$d\""; done
cat >"$T/metadata.json" <<JSON
{"frameCount": 200, "codec": "htj2k", "photometric": "MONOCHROME2", "modality": "OT",
 "window": {"center": [30000], "width": [60000], "function": "LINEAR"},
 "digests": {"algorithm": "xxh3-64", "frames": [$digests]}}
JSON
/home/user/dm/target/release/pack-series --metadata "$T/metadata.json" --frames "$T/frames" --output "$T/s.sbnd" >/dev/null
node client/viewer/check.mjs --series "$T/s.sbnd" --decoder htj2k --metrics ${2:-}
