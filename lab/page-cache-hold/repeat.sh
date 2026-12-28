#!/usr/bin/env bash
# usage: repeat.sh <runs> <rows.tsv> [<label>]: the viewer check's --leave at 9294846345, whose last way is the real
# back-forward cache, repeated on the gate's 3-frame grey-16 series; one row per run. docs/transport/evidence/admission.md §2026-12-27
set -uo pipefail
cd "$(git rev-parse --show-toplevel)"
source client/contract/browser_env.sh
require_browser
require_vendor
REV=${REV:-9294846345}
T="$(mktemp -d)"; trap 'rm -rf "$T" client/viewer/check-at-rev.mjs' EXIT
git show "$REV:client/viewer/check.mjs" >client/viewer/check-at-rev.mjs
mkdir "$T/frames"
for i in 000 001 002; do cp client/contract/frames/grey-16.j2c "$T/frames/$i.htj2k"; done
d="$(cat client/contract/frames/grey-16.xxh3)"
cat >"$T/metadata.json" <<JSON
{"frameCount": 3, "codec": "htj2k", "photometric": "MONOCHROME2", "modality": "OT",
 "window": {"center": [30000], "width": [60000], "function": "LINEAR"},
 "digests": {"algorithm": "xxh3-64", "frames": ["$d", "$d", "$d"]}}
JSON
"${CARGO_TARGET_DIR:-target}/release/pack-series" --metadata "$T/metadata.json" --frames "$T/frames" --output "$T/grey.sbnd" >/dev/null
[[ -s "$2" ]] || printf 'label\trun\tutc\trc\trestored\tnext_page\tfailures\n' >"$2"
cached='a page kept in the back-forward cache'
for k in $(seq 1 "$1"); do
  out="$(node client/viewer/check-at-rev.mjs --series "$T/grey.sbnd" --decoder htj2k --leave 2>&1)"; rc=$?
  fails="$(grep '^FAIL: ' <<<"$out" | tr '\t\n' '  ')"
  restored=yes; grep -q "$cached: the step back did not restore it" <<<"$fails" && restored=no
  next=filled; grep -q "$cached, 1 s after it is left: no fill" <<<"$fails" && next=refused
  grep -q '^viewer check: ' <<<"$out" || { restored='?'; next='?'; fails="did not finish: $(tail -n 3 <<<"$out" | tr '\t\n' '  ')"; }
  printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "${3:-unchanged}" "$k" "$(date -u +%H:%M:%S)" "$rc" "$restored" "$next" "$fails" >>"$2"
done
