#!/usr/bin/env bash
# C1: every file of client/ in the app's bundle is BASE's byte for byte; prints one JSON row. MUTATE=1 first changes
# controller.js in the work tree, so the check must fail, then puts it back.
#   unchanged.sh BASE    npm ci done; docs/app/evidence/react-native-runs-the-page.md §10
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
BASE=$1
TMP="$(mktemp -d)"
PLACEHOLDER=
[[ -e "$HERE/visit.json" ]] || { PLACEHOLDER=1; echo '{}' >"$HERE/visit.json"; }
trap 'rm -rf "$TMP"; [[ -z $PLACEHOLDER ]] || rm -f "$HERE/visit.json"; [[ ${MUTATE:-} != 1 ]] || git -C "$ROOT" checkout -q -- client/view/controller.js' EXIT
[[ ${MUTATE:-} != 1 ]] || echo "export const mutated = true;" >>"$ROOT/client/view/controller.js"
(cd "$HERE" && npx react-native bundle --platform android --dev false --entry-file index.js --bundle-output "$TMP/b.js" \
  --sourcemap-output "$TMP/b.map" --assets-dest "$TMP/assets" >"$TMP/log" 2>&1) || { cat "$TMP/log"; exit 1; }
node -e 'const m = JSON.parse(require("fs").readFileSync(process.argv[1])); for (const x of m.sections ?? [{ map: m }]) for (const s of x.map.sources) console.log(s)' "$TMP/b.map" |
  python3 -c 'import os,sys; root=sys.argv[1]; [print(os.path.relpath(os.path.normpath(os.path.join(sys.argv[2], l.strip())), root)) for l in sys.stdin]' "$ROOT" "$HERE" |
  grep '^client/' | sort -u >"$TMP/files"
changed=$(while read -r f; do git -C "$ROOT" diff --quiet "$BASE" -- "$f" || echo "$f"; done <"$TMP/files" | paste -sd, -)
python3 -c 'import json,sys; files=open(sys.argv[1]).read().split(); changed=[c for c in sys.argv[3].split(",") if c]
print(json.dumps({"check": "C1 client files unchanged", "base": sys.argv[2], "mutated": sys.argv[4] == "1", "holds": not changed and bool(files), "files": files, "changed": changed}))' \
  "$TMP/files" "$BASE" "$changed" "${MUTATE:-0}"
