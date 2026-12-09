set -uo pipefail
cd "${1:-.}"  # a checkout of claude/v0-simplify-client, run once per mutant (edit the sed line)
source client/contract/browser_env.sh
T=$(mktemp -d); mkdir $T/frames
for i in 000 001 002; do cp client/contract/frames/grey-16.j2c "$T/frames/$i.htj2k"; done
d="$(cat client/contract/frames/grey-16.xxh3)"
cat >"$T/metadata.json" <<JSON
{"frameCount": 3, "codec": "htj2k", "photometric": "MONOCHROME2", "modality": "OT",
 "window": {"center": [30000], "width": [60000], "function": "LINEAR"},
 "digests": {"algorithm": "xxh3-64", "frames": ["$d", "$d", "$d"]}}
JSON
target/release/pack-series --metadata "$T/metadata.json" --frames "$T/frames" --output "$T/grey.sbnd" >/dev/null
run() { echo "## $1"; node client/viewer/check.mjs --series "$T/grey.sbnd" --decoder htj2k --strip 2>&1 | grep -i "phone\|FAIL\|fail" | cut -c1-220; node client/viewer/check.mjs --series "$T/grey.sbnd" --decoder htj2k --phones 2>&1 | grep -ic "fail" | sed 's/^/phones fail lines: /'; }

cp client/viewer/strip.js "$T/strip.js.orig"
sed -i 's/const followsBar = !document.body.classList.contains("tap");/const followsBar = false;/' client/viewer/strip.js
run "mutant S3b: the line never follows the bar"
cp "$T/strip.js.orig" client/viewer/strip.js
git diff --stat
