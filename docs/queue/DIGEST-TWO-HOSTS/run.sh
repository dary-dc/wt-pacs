#!/usr/bin/env bash
# One host's half of the two-host digest check: the demo series of the three timed DBT sets at one commit, every
# output file's SHA-256, and what the host is. Run from a clone of wt-pacs:  bash run.sh RESULT_DIR [COMMIT]
set -euo pipefail
RES="$(mkdir -p "$1" && cd "$1" && pwd)"
COMMIT="${2:-ab2cc0fb070bbf281041b448d76cd60174e99a35}"
SRC="$(git rev-parse --show-toplevel)"
WT="$RES/tree"
git -C "$SRC" worktree add -q --detach "$WT" "$COMMIT"
cd "$WT"
command -v meson >/dev/null || pip install -q meson
{
  echo "date: $(date -u '+%Y-%m-%d %H:%M UTC')"
  echo "commit: $(git rev-parse HEAD)"
  echo "nproc: $(nproc)"
  lscpu | grep -E '^(Model name|Vendor ID|CPU family|Model|Stepping|Flags):' | sed 's/  */ /g'
  echo "kernel: $(uname -r)"
  echo "gcc: $(gcc --version | head -1)"
  echo "rustc: $(rustc --version)"
  echo "node: $(node --version)"
  echo "python: $(python3.11 --version)"
} >"$RES/host.txt"
t=$SECONDS
scripts/demo-series.sh "$RES/out" dbts_b1 dbts_c1 dbts_a1 >"$RES/demo-series.log" 2>&1
echo "demo-series seconds: $((SECONDS - t))" >>"$RES/host.txt"
lab/av1/.venv/bin/python -c 'import numpy, sys; print("numpy:", numpy.__version__)' >>"$RES/host.txt"
(cd "$RES/out" && find . -type f ! -name seconds | sort | xargs sha256sum) >"$RES/sha256.txt"
cp "$RES/out/seconds" "$RES/seconds.txt"
[[ -f "$RES/out/refused" ]] && cp "$RES/out/refused" "$RES/refused.txt"
(cd "$RES/out" && find . -type f -printf '%s %p\n' | sort -k2) >"$RES/bytes.txt"
echo done
