#!/usr/bin/env bash
# bash forced-wiring.sh <log>, from the product's root on the fix: the page held 1.5 s after the connect, before its touch
# screen is wired (the window a loaded host opens), check.mjs --phones once with the parent's wait and once with the fix's.
set -uo pipefail
log=$1
here="$(cd "$(dirname "$0")" && pwd)"
v=client/viewer/viewer.js c=client/viewer/check.mjs
cp $v $v.orig; cp $c $c.fix
sed -i 's/^const pair = await pairing.catch(/const pair = await new Promise((r) => setTimeout(r, 1500)).then(() => pairing).catch(/' $v
cmp -s $v $v.orig && { echo "the hold did not apply" >>"$log"; exit 1; }
one() {  # <label>
  : >"$here/one.log"; bash "$here/repeat.sh" 1 0 "$here/one.log" >/dev/null 2>&1
  echo "$1: $(sed -n '2p' "$here/one.log") $(sed -n '3p' "$here/one.log" | sed 's/^ *//')" >>"$log"
  rm -f "$here"/one-run1-*.txt "$here/one.log"
}
echo "# $(git rev-parse --short HEAD) and its working tree, $(date -u '+%Y-%m-%d %H:%M UTC')" >>"$log"
git show HEAD:$c >$c; one "parent's wait (the status line), page held"
cp $c.fix $c; one "fix's wait (the slider too), page held"
mv $v.orig $v; mv $c.fix $c
