# time.mjs's phone mode, dry-run headless (2026-12-07)

`CDP=http://127.0.0.1:9222 DIAL=127.0.0.1 node lab/resolution-preview/time.mjs /home/user/series OUT --cells dbts_b1:phone:wifi-near --arms "V,V',R" --rounds 2`
against a local headless Chromium 158 (`--remote-debugging-port=9222`), at `9ae632a72`, `dbts_b1` from `scripts/demo-series.sh`, series-server
built `--features telemetry`. It checks the path only: no phone, no adb (so `celsius` is null), no Wi-Fi, loopback; no number here is a phone's.
Six loads, none capped or failed; the three `.path-*.jsonl` are the servers' path samples, joined to the loads by the clock.
