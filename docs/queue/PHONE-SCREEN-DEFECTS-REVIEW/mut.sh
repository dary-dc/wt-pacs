#!/usr/bin/env bash
# Each mutant applied to the tip, check.mjs --phones run, the tree restored to HEAD.
cd /home/user/wt-pacs
export NODE_PATH=$(npm root -g)
S=/tmp/claude-0/q/s
run() { local name=$1; shift; "$@"; local changed; changed=$(git diff HEAD --stat | tail -1)
  node client/viewer/check.mjs --series $S/grey.sbnd --decoder htj2k --phones > /tmp/claude-0/q/mut-$name.txt 2>&1; rc=$?
  echo "$name [$changed] rc=$rc fails=$(grep -c '^FAIL' /tmp/claude-0/q/mut-$name.txt) | $(grep -m1 '^FAIL' /tmp/claude-0/q/mut-$name.txt | cut -c7-170)"
  git reset -q HEAD -- client/; git checkout -q -- client/; }
p() { perl -0pi -e "$1" "$2"; }
run A0-tip true
run M1-edge-fixed-20 p 's/8px \+ var\(--counts, 20px\)\)/8px + 20px)/' client/viewer/index.html
run M2-no-counts-observer p 's/\nelse new ResizeObserver\(\(\) => !countsEl[^\n]*//' client/viewer/viewer.js
run M3-fix-out git checkout abc59e2c7 -- client/viewer/viewer.js client/viewer/index.html
run M4-metrics-right-out p 's/(#metrics \{[^}]*?) right: calc\(2\.8em \+ var\(--right\)\);/$1/' client/viewer/index.html
run M5-no-view-resize p 's/\n  if \(canvas\.clientHeight !== before\) view\?\.resize\(size\(\)\);//' client/viewer/viewer.js
run M6-no-empty-guard p 's/!countsEl\.clientHeight \|\| makeRoom/makeRoom/' client/viewer/viewer.js
run M7-desktop-bar-observer-out p 's/\nif \(!tapMode\) new ResizeObserver[^\n]*//' client/viewer/viewer.js
run A1-tip true
