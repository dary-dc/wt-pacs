# time.mjs's phone mode with the dial reading, dry-run headless (2026-12-07)

`CDP=http://127.0.0.1:9222 DIAL=127.0.0.1 node lab/resolution-preview/time.mjs SERIES OUT --cells dbts_b1:phone:wifi-near --arms "V,V',R" --rounds 2`
from a fresh clone's worktree at `83b81a412` with `time.mjs`'s field renamed as in the next commit, against a local headless
Chromium 158 (`--remote-debugging-port=9222`); `dbts_b1` from `scripts/demo-series.sh`, series-server built `--features telemetry`.
It checks the path only: no phone, no adb (`celsius` null), no Wi-Fi, loopback; no number here is a phone's. Six loads, none capped,
failed or hidden; V's and V′'s carry `dialMs` (9–14 ms on loopback), R's none (its frames carry no dial stamps); `getStats` null
(Chromium 158). The path samples are a file a series and round, `t_ms` from each session's start, joined to a load by `session_id`
(*corrected 2026-12-07*; *was*: "from the row's `serverStartedAt`"); a run from 2026-12-07 later names the link in the file too. `summary.txt` is
`summary.py` on these rows, with no predictions file.
