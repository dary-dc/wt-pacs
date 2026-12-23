#!/usr/bin/env bash
# interleaved: variant x browser x rep, seeded order
cd /home/user/wt-pacs
S=/tmp/claude-0/-home-user-wt-pacs/b0985fd9-fef8-5a46-bf22-73c0d2a76604/scratchpad
export CARGO_TARGET_DIR=/tmp/claude-0/tgt NODE_PATH=$(npm root -g)
declare -A B=([c141]=$S/pw/b/chromium-1194/chrome-linux/chrome [c159]=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome)
python3 -c '
import random; random.seed(20261223)
r=[(v,b,i) for i in range(3) for v in ["base","tip","noPagehide","noDirect"] for b in ["c141","c159"]]
random.shuffle(r)
for x in r: print(*x)' > /tmp/claude-0/order.txt
echo "variant browser rep exit seconds why" > /tmp/claude-0/rows.txt
while read v b i; do
  cp /tmp/claude-0/var/$v/view.js client/view/view.js; cp /tmp/claude-0/var/$v/viewer.js client/viewer/viewer.js
  t0=$(date +%s.%N)
  out=$(CHROME_PATH=${B[$b]} timeout 180 node client/viewer/check.mjs --series /tmp/claude-0/ser/grey.sbnd --decoder htj2k --leave 2>&1); e=$?
  t=$(python3 -c "print(round($(date +%s.%N)-$t0,1))")
  why=$(echo "$out" | grep -m1 -o "1 s after a page [a-z ]*: no fill in 15 s.\{0,80\}\|before a page.\{0,80\}" | tr '\n' ' ')
  echo "$v $b $i $e $t $why" >> /tmp/claude-0/rows.txt
done < /tmp/claude-0/order.txt
git checkout -q -- client/view/view.js client/viewer/viewer.js
echo finished >> /tmp/claude-0/rows.txt
