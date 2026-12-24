#!/bin/bash
# Stands in for release/series-server: outlives check.mjs's SIGKILL, so `run.sh` stops the instrumented server with SIGTERM and it writes its profile.
LLVM_PROFILE_FILE="$SURFACE_OUT/prof/%p-%m.profraw" "$SURFACE_ROOT/target/cov/release/series-server" "$@" ${WS:+--websocket} &
wait
