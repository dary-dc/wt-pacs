# HOST-EXACT-4434

state: done
started: 2026-12-08 21:27 UTC
heartbeat: 2026-12-08 21:37 UTC
by: yEFCvGFR
outputs: claude/host-exact-4434 d983baa8f (a710fb882: lab/host/deploy.sh `pair` and its test, three mutants killed; 1f9e242fa: lab/net-client/exact.mjs and rounds.mjs; d983baa8f: docs/lines/transport.md); claude/net-check 9fcd95fd5 (1f9e242fa cherry-picked) and 18126aae7 (ask.json), run 48166131865; lab-host/jobs 20261208-2130-exact-pair and 20261208-2135-exact-back-h, both exit 0; rows in docs/queue/HOST-EXACT-4434/. No PR (none asked), nothing merged.

## Resume
Done. The host was put back on H without the exact server (job 20261208-2135-exact-back-h: exact stopped and removed, server and
web healthy), as found. Next: HOST-EXACT-4434-REVIEW (rows re-read from run 48166131865's job log, 147831404671).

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

## Result

**Measured** (one net-check run, 48166131865, its own lines copied in `HOST-EXACT-4434/net-check-48166131865.txt`; runner region
northcentralus, TCP connect about 129 ms to the host):

| arm | opens | Lossless, HTJ2K frame painted | wrong digest read failed | `l` to label, ms (3) | wrong digest, ms (3) | view fill, ms (3) |
| --- | --- | --- | --- | --- | --- | --- |
| ts | 3 | 3 of 3 | 3 of 3 | 1 292, 1 400, 1 691 | 1 388, 1 413, 1 423 | 3 614, 3 829, 3 898 |
| wasm | 3 | 3 of 3 | 3 of 3 | 1 375, 1 437, 1 530 | 1 411, 1 438, 7 876 | 3 949, 4 138, 4 363 |
| ws | 3 | 3 of 3 | 3 of 3 | 1 197, 1 278, 1 848 | 1 241, 1 273, 1 280 | 3 606, 3 623, 8 342 |

* **Rule met on every WebTransport check: the pair's exact series on UDP 4434 is reached from outside and its exact frame is
  painted and checked.** Each label ran *AV1 view* → *fetching lossless…* → *✓ Lossless*, and the paint after it was the exact
  frame's (`htj2k · 2063.7 KB`, decode 81-89 ms on SwiftShader). With frame 1's digest flipped in the browser, each read *Lossless
  check failed · AV1 view shown* and kept the view painted: the check is live on this path, not passed by default. ws (the exact
  server's own TCP 4434) the same, 3 of 3. No page error.
* **That the exact frame came over 4434 is derived, not observed**: the page dials what `/wt/dbts_b1/dev-transport.json` names;
  under EXACT_SERIES nginx answers that path from the exact server's transport volume (an exact `location =` match, which nginx
  prefers to the regex of EVERY_SERIES; `deploy/nginx/wt-pacs.conf.template`, read), and the exact server binds 4434
  (`compose.host.yml`); its health probe on 4434 passed in the deploy's answer. The check does not log the dialled port.
* **Also seen**: the web container's start accepted `dbts_b1` as `dbts_b1-q8-g8`'s exactSeries (its entrypoint refuses otherwise);
  the view fills at its window, 16 of 50 frames (10-bit 2560 x 3328 in 256 MiB), as HOST-FIRST-RUN-REVIEW derived. Two outliers,
  one each: a wrong-digest pass at 7.9 s (wasm) and a fill at 8.3 s (ws), causes not looked for.
* **deploy.sh**: `pair` exports SERIES, EXACT_SERIES and EXACT_WT_URL (the host's name, 4434) and adds `--profile pair` on the
  host's network; every other mode first removes an earlier pair's exact server, which the second job did on the host.
  Tested with stubs (`lab/host/runner_test.py`, 19 pass); its three mutants (no profile, no removal, 4433 for 4434) each fail it.
  `exact.mjs` was run here only against an unreachable address (it fails by name); its own control is the wrong-digest pass.
* **Fixtures and limits**: one host (2 vCPU, about 1 GB, about 50 Mbit/s, rootful Docker, host networking), one GitHub-hosted
  runner in one region, headless Chromium on SwiftShader, one optimal-quality series (`dbts_b1-q8-g8`, AV1 Q 8 G 8, 10-bit) and
  frame 1 of its exact series only, image claude/release-v0 4c07d34da, 3 rounds. The times are readings, not a rate; nothing about
  a phone, loss, other frames, a jump before `l`, or 4434 under the published mode.

**For the owner, in plain words**: the deployment has a second server whose only job is to hand out the lossless original of a
slice when you press the lossless button; it listens on its own port, 4434, which until now had never been reached from outside.
I taught the lab host's deploy script to start that second server, then had a GitHub machine open the DBT view over the internet
nine times and press the button: every time the lossless slice arrived, about 1.2 to 1.8 s after the press, was checked against
its fingerprint and only then labelled Lossless. To be sure the check is not a rubber stamp, each time I also corrupted the
fingerprint on its way to the browser, and every time the page said the check failed and kept the preview. So the port, the
firewall and the pair setup all work from outside. The host is back as it was. Nothing to decide.
