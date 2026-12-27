#!/usr/bin/env bash
# Interleaved rerun of check.mjs --leave at 562a1f7e45: base, C14, C15.
set -uo pipefail
cd /tmp/rv
source client/contract/browser_env.sh
require_browser
T="$(mktemp -d)"; mkdir "$T/frames"
for i in 000 001 002; do cp client/contract/frames/grey-16.j2c "$T/frames/$i.htj2k"; done
d="$(cat client/contract/frames/grey-16.xxh3)"
cat >"$T/metadata.json" <<JSON
{"frameCount": 3, "codec": "htj2k", "photometric": "MONOCHROME2", "modality": "OT",
 "window": {"center": [30000], "width": [60000], "function": "LINEAR"},
 "digests": {"algorithm": "xxh3-64", "frames": ["$d", "$d", "$d"]}}
JSON
target/release/pack-series --metadata "$T/metadata.json" --frames "$T/frames" --output "$T/grey.sbnd" >/dev/null
V=client/viewer/viewer.js; cp $V $T/viewer.orig
order="base c14 c15 c15 base c14 c14 c15 base"
n=0
for arm in $order; do
  n=$((n+1)); cp $T/viewer.orig $V
  case $arm in
    c14) grep -v '^addEventListener("pageshow", (e) => e.persisted && location.reload());$' $T/viewer.orig > $V ;;
    c15) grep -v '^addEventListener("pagehide", () => view.close());$' $T/viewer.orig > $V ;;
  esac
  [[ $arm == base ]] || ! cmp -s $V $T/viewer.orig || { echo "mutant not planted"; exit 1; }
  out=$(NODE_PATH=$(npm root -g) node client/viewer/check.mjs --series "$T/grey.sbnd" --decoder htj2k --leave 2>&1); ec=$?
  printf '%s\t%s\t%s\t%s\n' $n $arm $ec "$(echo "$out" | grep FAIL | cut -c1-110 | tr '\n' '|')"
done
cp $T/viewer.orig $V; git -C /tmp/rv status --short
