#!/usr/bin/env bash
# parent = viewer.js at 83f93b4a3, fix = at 63b7f8726 (= tip 5a86a3a21); interleaved, parent first in odd rounds.
cd /tmp/wt-rev
S=$1; G=$S/series/grey.sbnd; OUT=$S/page-check.rows
echo "# run_check.sh's steps runnable here (ts client; wasm-pack absent), headless Chromium (Playwright's), grey-16 x3; $(date -u +%FT%TZ)" > $OUT
steps=("check.mjs --client ts --cine" "check.mjs --client ts --preset on-demand" "check.mjs --strip" "check.mjs --strip --preset wider" "check.mjs --strip --preset on-demand" "check.mjs --phones" "check.mjs --leave" "check.mjs --cine --tabs" "level-check.mjs" "finger-check.mjs" "series-check.mjs" "fallback-check.mjs")
for r in 1 2; do
  arms="parent fix"; [[ $((r % 2)) == 0 ]] && arms="fix parent"
  for arm in $arms; do
    cp $S/viewer.$arm.js client/viewer/viewer.js
    for st in "${steps[@]}"; do
      set -- $st; f=$1; shift
      if [[ $f == check.mjs ]]; then o=$(timeout 400 node client/viewer/check.mjs --series $G --decoder htj2k "$@" 2>&1); else o=$(timeout 400 node client/viewer/$f 2>&1); fi
      x=$?
      echo "$r $arm [$st] exit=$x loop=$(echo "$o" | grep -c 'ResizeObserver loop') :: $(echo "$o" | grep -E 'FAIL|uncaught|Error' | head -2 | tr '\n' '|' | cut -c1-200)" >> $OUT
    done
  done
done
cp $S/viewer.fix.js client/viewer/viewer.js
echo done >> $OUT
