set -e
S=/home/user/view; T=/tmp/claude-0/timing/series; rm -rf "$T"; mkdir -p "$T/frames"
d="$(cat $S/client/contract/frames/grey-16.xxh3)"; ds=""
for i in $(seq 0 199); do cp $S/client/contract/frames/grey-16.j2c "$T/frames/$(printf %03d $i).htj2k"; ds="$ds\"$d\","; done
cat >"$T/metadata.json" <<JSON
{"frameCount": 200, "codec": "htj2k", "photometric": "MONOCHROME2", "modality": "OT",
 "window": {"center": [30000], "width": [60000], "function": "LINEAR"},
 "digests": {"algorithm": "xxh3-64", "frames": [${ds%,}]}}
JSON
/home/user/target/release/pack-series --metadata "$T/metadata.json" --frames "$T/frames" --output "$T/grey200.sbnd" >/dev/null
ls -la $T/grey200.sbnd
