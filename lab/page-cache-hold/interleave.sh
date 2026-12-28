#!/usr/bin/env bash
# usage: interleave.sh <runs per arm> <rows.tsv> <seed> <unchanged rev> <fix rev>: repeat.sh's one run at a time, the
# page's view files at either rev, in an order the seed shuffles.
set -uo pipefail
cd "$(git rev-parse --show-toplevel)"
files=(client/view/view.js client/view/view-worker.js client/viewer/viewer.js)
for arm in $(python3 -c "import random,sys; a=['unchanged','fix']*int(sys.argv[1]); random.Random(int(sys.argv[2])).shuffle(a); print(*a)" "$1" "$3"); do
  if [[ $arm == unchanged ]]; then git checkout -q "$4" -- "${files[@]}"; else git checkout -q "$5" -- "${files[@]}"; fi
  bash lab/page-cache-hold/repeat.sh 1 "$2" "$arm"
done
git checkout -q HEAD -- "${files[@]}"
