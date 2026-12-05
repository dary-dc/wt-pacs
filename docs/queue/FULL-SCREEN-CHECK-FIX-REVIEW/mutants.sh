#!/usr/bin/env bash
# bash mutants.sh <log>, from the product's root: each mutant applied to the page, check.mjs --phones once, restored.
set -uo pipefail
log=$1
here="$(cd "$(dirname "$0")" && pwd)"
mutate() {  # <name> <file> <sed expression>
  cp "$2" "$2.orig"
  sed -i "$3" "$2"
  if cmp -s "$2" "$2.orig"; then echo "$1: the mutation did not apply" >>"$log"; mv "$2.orig" "$2"; return; fi
  : >"$here/one.log"
  bash "$here/repeat.sh" 1 0 "$here/one.log" >/dev/null 2>&1
  if grep -q '^run 1 pass' "$here/one.log"; then echo "$1: SURVIVED" >>"$log"; else echo "$1: killed by $(sed -n '3p' "$here/one.log" | sed 's/^ *//')" >>"$log"; fi
  rm -f "$here"/one-run1-*.txt "$here/one.log"
  mv "$2.orig" "$2"
}
echo "# $(git rev-parse --short HEAD) with the check's fix, $(date -u '+%Y-%m-%d %H:%M UTC')" >>"$log"
mutate "the control's press removed" client/viewer/fullscreen.js 's/^  button.onclick = toggle;$//'
mutate "a tap never shows the panel" client/viewer/screen.js 's/return () => set(!panel.classList.contains("shown"));/return () => set(false);/'
mutate "the control never shown" client/viewer/fullscreen.js 's/button.hidden = !doc.fullscreenEnabled;/button.hidden = true;/'
