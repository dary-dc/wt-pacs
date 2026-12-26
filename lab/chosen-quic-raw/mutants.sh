#!/usr/bin/env bash
# The verdict of OUT into OUT/verdict.jsonl, then the verdict's own checks on copies of OUT, each into OUT/mutants.txt:
# one frame's digest altered in the first fill, then its session's leaf hash altered. Each must make the verdict fail.
#   lab/chosen-quic-raw/mutants.sh SERIES.sbnd OUT
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
SBND=$1 OUT=$2
python3 "$HERE/verdict.py" "$SBND" "$OUT" | tee "$OUT/verdict.jsonl"
visit=$(ls "$OUT" | grep -m1 -- '-fill$') || { echo "no fill visit: no mutant" | tee "$OUT/mutants.txt"; exit 0; }
: >"$OUT/mutants.txt"
for mutant in frame leaf; do
  rm -rf /tmp/mutant && cp -R "$OUT" /tmp/mutant
  python3 - "/tmp/mutant/$visit/fill.json" "$mutant" <<'PY'
import json, sys
path, mutant = sys.argv[1:]
record = json.load(open(path))
flip = lambda h: ("0" if h[0] != "0" else "1") + h[1:]
if mutant == "frame":
    record["frames"]["0"]["sha256"] = flip(record["frames"]["0"]["sha256"])
else:
    record["sessions"][0]["peer_cert_sha256"] = flip(record["sessions"][0]["peer_cert_sha256"])
json.dump(record, open(path, "w"))
PY
  python3 "$HERE/verdict.py" "$SBND" /tmp/mutant >/tmp/mutant.jsonl && code=0 || code=$?
  echo "$mutant altered in $visit: verdict exit $code; $(grep "\"$visit\"" /tmp/mutant.jsonl | head -c 300)" | tee -a "$OUT/mutants.txt"
done
