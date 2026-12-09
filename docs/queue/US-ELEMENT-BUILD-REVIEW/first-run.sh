# E arm's first picture, 9015766b7 (tip) against the fix, interleaved ABBA by round, on rules.mjs's synthetic ramp.
set -e
cd /home/user/fresh
export PATH=/home/user/venv/bin:$PATH PYTHON=/home/user/venv/bin/python NODE_PATH=$(npm root -g)
M=$1; ROUNDS=${2:-4}
[ -d $M/series ] || node $M/mkseries.mjs $M
put() { if [ $1 = fix ]; then cp /home/user/fix/client/view/view-worker.js /home/user/fix/client/view/element.js client/view/; else git checkout -q -- client/view/view-worker.js client/view/element.js; fi; }
for r in $(seq 0 $((ROUNDS-1))); do
  if [ $((r % 2)) = 0 ]; then order="tip fix"; else order="fix tip"; fi
  for v in $order; do
    put $v
    node lab/element/paths/race.mjs $M/series $M/rows-$v.jsonl --arms E --sets ramp --rounds 1 2>&1 | sed "s/^/$v r$r: /"
  done
done
git checkout -q -- client/view/view-worker.js client/view/element.js
git status --short | head
