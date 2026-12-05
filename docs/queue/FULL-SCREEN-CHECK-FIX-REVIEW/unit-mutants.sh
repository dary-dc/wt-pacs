#!/usr/bin/env bash
# bash unit-mutants.sh <log>, from the product's root: seven mutants of fullscreen.js (FULL-SCREEN-REVIEW's seven kinds), fullscreen.test.mjs each.
set -uo pipefail
log=$1 f=client/viewer/fullscreen.js
m() {  # <name> <sed expression>
  cp $f $f.orig; sed -i "$2" $f
  if cmp -s $f $f.orig; then echo "$1: did not apply" >>"$log"
  elif node --test client/viewer/fullscreen.test.mjs >/dev/null 2>&1; then echo "$1: SURVIVED" >>"$log"
  else echo "$1: killed" >>"$log"; fi
  mv $f.orig $f
}
echo "# $(git rev-parse --short HEAD), $(date -u '+%Y-%m-%d %H:%M UTC')" >>"$log"
m "listener" 's/doc.addEventListener("fullscreenchange", follow);//'
m "hidden" 's/button.hidden = !doc.fullscreenEnabled;/button.hidden = false;/'
m "guard" 's/if (button.hidden) return;//'
m "navigationUI" 's/{ navigationUI: "hide" }//'
m "catch" 's/).catch(() => {});/);/'
m "title" 's/"Leave full screen (f)" : "Full screen (f)"/"Full screen (f)" : "Full screen (f)"/'
m "exit branch" 's/doc.fullscreenElement ? doc.exitFullscreen() : /false ? doc.exitFullscreen() : /'
