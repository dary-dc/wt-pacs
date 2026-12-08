# HOST-EXACT-4434

state: started
started: 2026-12-08 21:27 UTC
heartbeat: 2026-12-08 21:31 UTC
by: yEFCvGFR
outputs: claude/host-exact-4434 1f9e242fa (a710fb882: lab/host/deploy.sh `pair` and its test; 1f9e242fa: lab/net-client/exact.mjs, rounds.mjs)

## Resume
Job 20261208-2130-exact-pair pushed on lab-host/jobs (deploy.sh 4c07d34da pair dbts_b1-q8-g8 dbts_b1, job commit a710fb882);
claude/net-check at 9fcd95fd5 (exact.mjs cherry-picked, ask.json not yet changed). Next: read results/20261208-2130-exact-pair on
lab-host/results; if exit 0, push ask.json `{"series": "dbts_b1-q8-g8", "decoder": "htj2k", "arms": ["ts","wasm","ws"], "rounds": 3,
"check": "exact", "block": "exact-4434"}` on claude/net-check, read the run's job log (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/net-check);
then a job `deploy.sh 4c07d34da5a40701baaa0ee342acacc68ec4d02f` (job commit a710fb882) to put the host back on H without the exact server.

## Protocol (written 2026-12-08 21:30 UTC, before any row, by this session)

* **What is exercised**: the deploy's `pair` profile on the lab host, on the host's network (`compose.host.yml`): the series
  server on 4433 serving `dbts_b1-q8-g8` (the host's optimal-quality DBT view, AV1 Q 8 G 8) among the host's series, and the
  `exact` server on UDP and TCP 4434 serving its exact series `dbts_b1` (HTJ2K, 50 x 2560 x 3328, 10 of 16 bits), the image of
  claude/release-v0 4c07d34da. The page reads the exact series' transport file at `/wt/dbts_b1/dev-transport.json`, which under
  EXACT_SERIES names 4434.
* **The check** (`lab/net-client/exact.mjs`, one GitHub-hosted runner, headless Chromium): open `?series=dbts_b1-q8-g8`, wait for
  the fill's report and the lossless button, press `l` on frame 1, read the label and the paint after it. Then a second open with
  frame 1's digest in the exact series' metadata flipped on its way to the page (a route in the browser), pressed the same way.
* **Arms**: ts, wasm, ws in `lab/order.mjs`'s rotation, 3 rounds: 9 opens, 18 passes.
* **Rule**, per WebTransport check (ts, wasm): **pass** when the label settles on "✓ Lossless", the paint after it is the HTJ2K
  exact frame's (overlay `htj2k…`), no page error, and the wrong digest reads "Lossless check failed" and never Lossless. Every
  WebTransport check passing: **the pair's exact series on UDP 4434 is reached from outside and its exact frame is painted and
  checked**. Any failing: why, from its lines. ws (the exact server's own TCP 4434) is reported and judged the same way, not
  decided separately.
* **Readings reported, not decided**: time from `l` to the label, first picture, the runner's region and RTT (`where.sh`).
* **Limits named before**: one host (about 50 Mbit/s), one optimal-quality series, frame 1 only, SwiftShader GL, a runner
  region GitHub picks; no rate is claimed.
