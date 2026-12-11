#!/usr/bin/env bash
# BBR-CUBIC-RANDOM's relay rig: RANKED-ADOPT's (client, fixtures), plus this branch with log.patch built with
# `lab-classify,telemetry` as CLS_BIN.     R=<scratch> A=<commit> bash lab/bbr-cubic-random/build-rig.sh
set -euxo pipefail
R=${R:?a scratch directory}; A=${A:?this branch at its commit}; REPO=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)
bash "$REPO/lab/ranked-adopt/build-rig.sh"
[[ -d $R/cls ]] || { git -C "$REPO" worktree add -f "$R/cls" "$A"; git -C "$R/cls" apply "$REPO/lab/ranked-deep-cause/log.patch"; }
(cd "$R/cls" && cargo build --release --quiet -p series-server --features series-server/lab-classify,series-server/telemetry)
echo "CLS_BIN=$R/cls/target/release/series-server"
