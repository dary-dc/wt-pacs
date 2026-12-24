state: done
started: 2026-12-24 22:34 UTC
heartbeat: 2026-12-24 22:39 UTC
by: jYtcjtwK
outputs: claude/app-cost-parity-fix 895d61dea, PR 837; claude/app-cost-parity-store 305014301, PR 836

## Resume

2026-12-24 22:38 UTC: steps 1-3 pushed (fc33dad6b, d21cf5369 on claude/app-cost-parity-fix; PR 836 for D3); running scripts/gate.sh --quick --brief --log /tmp/wt-ledger/docs/queue/APP-COST-PARITY-FIX/gate.log; next: PR into claude/app-client-cost, done
2026-12-24 22:37 UTC: steps 1,3 done: fc33dad6b on claude/app-cost-parity-fix; D3 305014301 on claude/app-cost-parity-store, draft PR 836 into claude/app-trial-compose (not built here: needs ingest payload); next: client-cost-emulated.md corrected in place + verdict-rederived.json, then PR into claude/app-client-cost
2026-12-24 22:36 UTC: step 1 done fc33dad6b (costs.py before-launch ticks, run.sh pre-launch sample, tests mutated x3); next: client-cost-emulated.md corrected in place (re-derived K/C cpu 1.71 (1.65-1.80), B/C 1.73 (1.68-1.75), B/K 1.01 (0.96-1.04)), then D3 store bound on claude/app-trial-compose
2026-12-24 22:34 UTC: claimed. Next: the brief.

## Result

D1, D2, D3 fixed; nothing run on a phone or an emulator.
* D1 (`claude/app-cost-parity-fix`, PR 837 into `claude/app-client-cost`): `costs.py` counts a process absent from a sample taken before the launch from zero; `run.sh` takes that sample (`before.jsonl`); a run without one counts the arm's own package from zero (force-stopped before every launch). Three mutants each fail a test.
* Re-derived from the committed samples, no rerun (*derived*, `verdict-rederived.json`): processor K ÷ C 1.71 × (1.65–1.80), was 1.73 × (1.65–3.56); B ÷ C 1.73 × (1.68–1.75); B ÷ K 1.01 × (0.96–1.04). Matches the resources page's 1.71 × (1.65–1.80). Memory unchanged; P2, P3 still hold.
* D2: §The arms corrected in place, dated: K's app speaks WebSocket (`Carrier.kt`) to `loopback-relay` on the runner, which holds the QUIC; K pays neither QUIC nor TLS.
* D3 (`claude/app-cost-parity-store` 305014301, PR 836 into `claude/app-trial-compose`): the store holds `VIEW_MEMORY` 256 MiB, not the series. `dbts_a1` decoded is 217.7 MiB, so the run is not moved.
* Fixtures and limits: one emulator (API 36, x86_64, swiftshader) on one runner, `dbts_a1` 56 frames, 7 rounds; ratios on that runner only.
* Gate: stopped at prerequisites (no WASM toolchain in the container); comment budget, line-doc size, the cost tests run by hand; links' 4 failures are the base's. The Compose core not built (needs the decoders' payload); `before.jsonl` untested on an emulator until the next run.
* Plain words: the counting tool forgot the start-up work of an app when it was already running at the first reading. Corrected, the web page in an app costs about 1.7 times the processor of the app without it, every round between 1.65 and 1.8, no longer a puzzling spread. The page also said the web-page app ran the fast network protocol itself; it did not, a helper on the test machine did. And the comparison app kept the whole study in memory where our page keeps at most 256 MiB; now both keep the same.
