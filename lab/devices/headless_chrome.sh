#!/usr/bin/env bash
# Chromium, headless and throttled to two cores, in Playwright's container: release_round.sh's dry run's browser, its profile in PROFILE.
exec nice -n 19 ionice -c3 taskset -c 4,5 podman run --rm --network host --shm-size 2g --security-opt label=disable -v "$PROFILE:$PROFILE" \
  mcr.microsoft.com/playwright:v1.56.1-noble sh -c 'exec /ms-playwright/chromium-*/chrome-linux/chrome "$@"' sh \
  --headless=new --no-sandbox --enable-unsafe-swiftshader --window-size=1280,800 "$@"
