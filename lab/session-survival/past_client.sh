#!/usr/bin/env bash
# Writes a revision's client into client/arm-NAME/, with the worker.js beside it that page.js's `client=` starts,
# and prints the path run.mjs's `--clients NAME=` takes. Refuses a revision whose imports differ from the tree's.
#
#   lab/session-survival/past_client.sh NAME REV
set -euo pipefail
cd "$(dirname "$0")/../.."
NAME="${1:?name}" REV="${2:?revision}"
DIR="client/arm-$NAME"
git diff --quiet "$REV" -- client/transport/ts client/view/clock.js client/decode/xxh3.js lab/session-survival/observe.js \
  || { echo "$REV's session, clock, hash or observer differs from the tree's: an arm would mix them" >&2; exit 1; }
mkdir -p "$DIR"
for f in consumer downloader cache; do git show "$REV:client/transport/$f.js" > "$DIR/$f.js"; done
printf 'import "/lab/session-survival/observe.js";\nimport "/%s/downloader.js";\n' "$DIR" > "$DIR/worker.js"
echo "/$DIR/consumer.js"
