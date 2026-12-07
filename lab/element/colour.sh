#!/usr/bin/env bash
# docs/video-containers/evidence/element-colour-match.md §1, from a fresh checkout.
#   lab/element/colour.sh dry     the three sound sets, headless Chromium and Firefox, software only
#   lab/element/colour.sh phone   the same forms played by Chrome on the phone adb sees (not run yet); the painted reference stays the desktop's;
#                                 RUN/decoders.txt names each load's decoder from RUN/logcat.txt
# DATA, FORMS and RUN default under the repository's target/; Firefox needs PLAYWRIGHT_BROWSERS_PATH (README.md).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
TARGET="$HERE/../../target"
DATA="${DATA:-$TARGET/data}" FORMS="${FORMS:-$TARGET/colour}" RUN="${RUN:-$TARGET/colour-run-$1}"
SETS="${SETS:-uscine_crc1,usrgb_crc,usrgb_apollo}"
export NODE_PATH="${NODE_PATH:-/opt/node-tools/node_modules}" SETS
OUT="$DATA" "$HERE/../av1/fetch_data.sh" ${SETS//,/ }
"$HERE/../av1/.venv/bin/python" "$HERE/colour.py" "$DATA" "$FORMS" ${SETS//,/ }
case "$1" in
  dry) node "$HERE/colour.mjs" "$FORMS" "$RUN" 2 chromium,firefox ;;
  phone)
    node "$HERE/colour.mjs" "$FORMS" "$RUN" 0 chromium   # the painted reference only
    PORT=8723; adb reverse tcp:$PORT tcp:$PORT
    PORT=$PORT node "$HERE/colour.mjs" "$FORMS" "$RUN" 2 android ;;
  *) echo "usage: colour.sh dry|phone" >&2; exit 2 ;;
esac
"$HERE/../av1/.venv/bin/python" "$HERE/colour_score.py" "$FORMS" "$RUN" > "$RUN/scores.jsonl"
if [ "$1" = phone ]; then python3 "$HERE/load_decoders.py" "$RUN" android > "$RUN/decoders.txt"; fi
