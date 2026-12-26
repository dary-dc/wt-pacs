state: done
started: 2026-12-26 12:16 UTC
heartbeat: 2026-12-26 12:47 UTC
by: qCEEtCHj
outputs: claude/server-restart-reset, 04b52f4dd, PR 991

## Resume

2026-12-26 12:45 UTC: 9993d0a28: results and verdict pushed (rest step 0.42-0.53 s keyed vs 3.47-3.49 s per-process; fill whole median 3.0 vs 6.0 s). Next: gate (scripts/gate.sh --brief), draft PR into claude/release-v0, line doc docs/lines/transport.md, done.
2026-12-26 12:34 UTC: 7e4d6690f: protocol pre-registered (docs/transport/evidence/server-restart.md §2026-12-26), harness lab/server-restart/page.mjs. Binaries keyed/per-process built from this branch into /tmp/wt-queue/bin; series target/g2048x24.sbnd (gen_htj2k_fixtures.sh g2048, first 24). Next: counted run, seed 26, 3 rounds, ICMP port-unreachable dropped on lo; rows to docs/transport/evidence/server-restart/chromium-2026-12-26/.
2026-12-26 12:19 UTC: a1f978640: endpoint_config_from + ring + restart test carried onto release-v0 (test passes; mutant EndpointConfig::default fails at 5 s). Next: protocol section in docs/transport/evidence/server-restart.md pushed before runs, then a Chromium harness (lab) killing/restarting series-server on loopback, both arms, seeded, 3 rounds x {fill, rest}.
2026-12-26 12:16 UTC: claimed. Next: the brief.

## Result

Done. `claude/server-restart-reset` `04b52f4dd`, draft PR 991 into `claude/release-v0`. Evidence: `docs/transport/evidence/server-restart.md` §2026-12-26, rows in `server-restart/chromium-2026-12-26/`.
Carried from `adeaf2ea9`: `endpoint_config_from` (both keys from the TLS key), `ring`, the restart test (adapted to the release's `BoundServer`). The test passes. Its mutant, `EndpointConfig::default()`, fails with the session still open at 5 s.
Protocol pushed at `7e4d6690f` before the counted run. Seed 26, 12 visits, no miss. Release page, headless Chromium 159, loopback, ICMP unreachable dropped, SIGKILL then an immediate restart. Measured, behaviour and order:
- At rest, a step after the restart: 423/428/525 ms keyed (a stateless reset at the ask); 3473/3475/3486 ms per-process (no reset, the downloader's 3 s stall watchdog).
- A fill, whole: 2.5/3.0/5.8 s keyed; 5.9/6.0/10.5 s per-process. The prediction of a tie is refuted.
Verdict: the page waits without the fix and not with it (5 of 6 rounds). So the PR is offered for browsers too.
Residual: in 1 of 3 fill rounds the reset came only at 3 s, the watchdog's moment, because no client packet reached the new server sooner (derived). No new row: this is the case UNDER-PAGE-WHOLE-RESTART-UNHEARD-FIX already owns (its gap arm and keep-alive). On the page the watchdog bounds it at 3 s, never worse than without the fix.
Limits: one container, loopback, a pilot (not counted) with ICMP let through closed both arms at 1 ms by ECONNREFUSED. A new key file at the restart behaves as before.
Not run: `scripts/gate.sh` stops at prerequisites (no WASM client build; nothing installed); CI did not run. `cargo test -p series-server -p native-client` green, comment budget ok, line docs within size.
For the owner: when the server restarts, a reader's next click in the browser used to wait about 3.5 s, and a download lost about 3 s, until the viewer's own timer gave up. With the fix the restarted server says at once that the old connection is over, and the click takes about half a second. Decide whether PR 991 goes into the release.
