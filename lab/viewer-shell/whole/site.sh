#!/usr/bin/env bash
# The tree the app serves its page from: the release's viewer at REV, its view and decoders' builds replaced by this
# folder's, its transport, decode and paint left out, the page's background let through. docs/native/evidence/under-page-whole.md
#   lab/viewer-shell/whole/site.sh REV SITE VIEW.metadata.json EXACT_ID EXACT.metadata.json WT_URL CERT_SHA256
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
REV=$1 SITE=$2 VIEW_META="$(realpath "$3")" EXACT_ID=$4 EXACT_META="$(realpath "$5")" WT_URL=$6 CERT=$7
rm -rf "$SITE" && mkdir -p "$SITE/series/$EXACT_ID" "$SITE/wt" "$SITE/lab/viewer-shell/whole"
git -C "$ROOT" archive "$REV" client | tar -C "$SITE" -xf -
cd "$SITE/client"
rm -rf transport native contract scripts telemetry README.md
find decode -type f ! -name depth-cut.js -delete
find paint -type f ! -name voi.js ! -name reference.js -delete
find . -name '*.test.*' -delete -o -name '*check*' -delete -o -name '*.sh' -delete
rm -f view/view-worker.js
cp "$HERE/view.js" view/view.js
cp "$HERE/wasm-glue.js" decode/wasm-glue.js
cp "$HERE/drive.js" "$SITE/lab/viewer-shell/whole/"
# The page's one change: its black behind the picture, which would hide the app's view below.
cp viewer/index.html viewer/index.html.orig
python3 -I - viewer/index.html <<'PY'
import sys
p = sys.argv[1]
s = open(p).read()
s = s.replace("</head>", "<style>html, body { background: transparent; }</style>\n</head>", 1)
s = s.replace("</body>", '<script type="module" src="/lab/viewer-shell/whole/drive.js"></script>\n</body>', 1)
open(p, "w").write(s)
PY
diff viewer/index.html.orig viewer/index.html >"$SITE/index.diff" || true
rm viewer/index.html.orig
cp "$VIEW_META" "$SITE/series/metadata"
cp "$EXACT_META" "$SITE/series/$EXACT_ID/metadata"
printf '{"wt_url": "%s", "cert_sha256": "%s", "client": "ts"}\n' "$WT_URL" "$CERT" >"$SITE/wt/dev-transport.json"
(cd "$SITE" && find . -type f | sort) >"$SITE.files"
