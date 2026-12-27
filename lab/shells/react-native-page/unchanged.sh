#!/usr/bin/env bash
# C1: every file of client/ in the app's bundle is BASE's byte for byte, none of the files the page says run unchanged is
# swapped by metro.config.js or rewritten by transformer.js, and each is in the bundle; prints one JSON row.
# MUTATE=1 appends a line to controller.js; MUTATE=rewrite adds a rewrite of controller.js to REWRITES; either must fail it.
#   unchanged.sh BASE    npm ci done; docs/app/evidence/react-native-runs-the-page.md §10
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
BASE=$1
MUTATE=${MUTATE:-0}
UNCHANGED="client/view/controller.js client/view/store.js client/view/clock.js client/decode/depth-cut.js
  client/transport/consumer.js client/paint/voi.js client/native/src/paint.wgsl"
TMP="$(mktemp -d)"
PLACEHOLDER=
[[ -e "$HERE/visit.json" ]] || { PLACEHOLDER=1; echo '{}' >"$HERE/visit.json"; }
restore() {
  [[ -z $PLACEHOLDER ]] || rm -f "$HERE/visit.json"
  [[ $MUTATE != 1 ]] || git -C "$ROOT" checkout -q -- client/view/controller.js
  [[ $MUTATE != rewrite ]] || cp "$TMP/transformer.js" "$HERE/transformer.js"
  rm -rf "$TMP"
}
trap restore EXIT
case $MUTATE in
  1) echo "export const mutated = true;" >>"$ROOT/client/view/controller.js" ;;
  rewrite)
    cp "$HERE/transformer.js" "$TMP/transformer.js"
    sed -i 's|^const REWRITES = {$|&\n  [path.join(ROOT, "client/view/controller.js")]: [["export class Controller", "export const mutated = true;\\nexport class Controller"]],|' \
      "$HERE/transformer.js"
    grep -q 'controller.js")]' "$HERE/transformer.js" ;;
esac
(cd "$HERE" && npx react-native bundle --platform android --dev false --entry-file index.js --reset-cache --bundle-output "$TMP/b.js" \
  --sourcemap-output "$TMP/b.map" --assets-dest "$TMP/assets" >"$TMP/log" 2>&1) || { cat "$TMP/log"; exit 1; }
node -e 'const m = JSON.parse(require("fs").readFileSync(process.argv[1])); for (const x of m.sections ?? [{ map: m }]) for (const s of x.map.sources) console.log(s)' "$TMP/b.map" |
  python3 -c 'import os,sys; root=sys.argv[1]; [print(os.path.relpath(os.path.normpath(os.path.join(sys.argv[2], l.strip())), root)) for l in sys.stdin]' "$ROOT" "$HERE" |
  grep '^client/' | sort -u >"$TMP/files"
(cd "$HERE" && node -e 'const path = require("path"); const rel = (t) => Object.keys(t).map((f) => path.relative(process.argv[1], f));
  console.log(JSON.stringify({ swapped: rel(require("./metro.config.js").SWAPPED), rewritten: rel(require("./transformer.js").REWRITES) }))' \
  "$ROOT") >"$TMP/tables"
changed=$(while read -r f; do git -C "$ROOT" diff --quiet "$BASE" -- "$f" || echo "$f"; done <"$TMP/files" | paste -sd, -)
python3 -c 'import json,sys
files=open(sys.argv[1]).read().split(); changed=[c for c in sys.argv[3].split(",") if c]; t=json.load(sys.stdin)
unchanged=sys.argv[5].split(); touched=[f for f in unchanged if f in t["swapped"] or f in t["rewritten"]]; absent=[f for f in unchanged if f not in files]
print(json.dumps({"check": "C1 client files unchanged", "base": sys.argv[2], "mutated": sys.argv[4], "holds": not changed and not touched and not absent,
  "files": files, "changed": changed, "swapped": t["swapped"], "rewritten": t["rewritten"], "unchanged": unchanged, "touched": touched, "absent": absent}))' \
  "$TMP/files" "$BASE" "$changed" "$MUTATE" "$UNCHANGED" <"$TMP/tables"
