#!/usr/bin/env bash
# The dry run's stand-in for the phone's Chrome: a local Chromium on DevTools port 9222, stopped and started again.
#   RESTART=lab/element/paths/local-chrome.sh CDP=http://127.0.0.1:9222 node lab/element/paths/race.mjs ...
#   PROFILE=DIR keeps one profile across runs, as the phone does (default: a new one a run).
CHROME=${CHROME:-$(NODE_PATH=$(npm root -g) node -e 'console.log(require("playwright").chromium.executablePath())')}
pkill -f 'remote-debugging-port=9222' || true
sleep 0.5
setsid nohup "$CHROME" --headless=new --no-sandbox --remote-debugging-port=9222 --autoplay-policy=no-user-gesture-required \
  --user-data-dir="${PROFILE:-$(mktemp -d)}" about:blank >/dev/null 2>&1 &
