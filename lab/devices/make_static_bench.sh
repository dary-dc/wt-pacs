#!/usr/bin/env bash
# Cell 1's static bench as one directory to put behind any HTTPS host that sends COOP same-origin and COEP
# require-corp: the client's committed code, the kit's page, and the two series as SBND. lab/devices/README.md §Cell 1 from static HTTPS
#
#   lab/devices/make_static_bench.sh OUT HTJ2K.sbnd VIEW.sbnd
#
# The bundles are those the round serves (round-2.md §Fixtures); they land as bundles/dbts_b1.sbnd and
# bundles/dbts_b1-q8-g8.sbnd, the names the page fetches. Open OUT/lab/devices/static-bench.html.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
OUT="${1:?usage: make_static_bench.sh OUT HTJ2K.sbnd VIEW.sbnd}"
HTJ2K="${2:?the exact series bundle}"
VIEW="${3:?the view bundle}"
mkdir -p "$OUT/lab/devices/bundles"
git -C "$ROOT" ls-files -z client lab/order.mjs lab/devices | (cd "$ROOT" && xargs -0 cp --parents -t "$OUT")
cp "$HTJ2K" "$OUT/lab/devices/bundles/dbts_b1.sbnd"
cp "$VIEW" "$OUT/lab/devices/bundles/dbts_b1-q8-g8.sbnd"
du -sh "$OUT"
