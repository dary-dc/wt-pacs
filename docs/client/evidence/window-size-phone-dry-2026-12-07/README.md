# window-size's phone path, dry-run headless (2026-12-07)

`CDP=http://127.0.0.1:9222 HOST=127.0.0.1 TREE=. DIR=<dbts_b1 from scripts/demo-series.sh> SET=dbts_b1 GS=8 WS=8,15 RUNS=1 node lab/window-size/run.mjs`
against a local headless Chromium 158 over CDP, at `17f512cbe`. It checks the path only: three visits, none failed; no adb, so
`rendererPssKb` and `celsius` are null; `deviceMemory` is the cloud host's. No number here is a phone's.
