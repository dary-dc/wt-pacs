#!/usr/bin/env bash
# build.sh DIR: the server at this commit in a work tree at DIR, quinn-proto with the lab patch beside the product's
# two, built `lab-levers,telemetry`; pacing is off only where WTPACS_LAB_NO_PACING is set. Prints the binary's path.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(git -C "$HERE" rev-parse --show-toplevel)"
DIR="${1:?usage: build.sh DIR}"
git -C "$ROOT" worktree add --detach "$DIR" HEAD >/dev/null
cp "$HERE/quinn-proto-0.11.19-lab-no-pacing.patch" "$DIR/patches/"
sed -i 's/WHAT="probe-every-space reply-repeated-initial"/WHAT="probe-every-space reply-repeated-initial lab-no-pacing"/' "$DIR/scripts/patch_crate.sh"
grep -q 'lab-no-pacing"' "$DIR/scripts/patch_crate.sh"
(cd "$DIR" && cargo build --release -q -p series-server --features lab-levers,telemetry)
echo "$DIR/target/release/series-server"
