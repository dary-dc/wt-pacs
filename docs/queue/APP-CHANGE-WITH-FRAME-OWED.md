state: done
started: 2026-12-24 03:57 UTC
heartbeat: 2026-12-24 05:18 UTC
by: ocy4rtqY
outputs: claude/app-change-frame-owed d42cd7d06, PR 806

## Resume

2026-12-24 05:11 UTC: Counted port rows committed: 6/6 Wi-Fi losses lose the frame (truncated, not re-asked), 6/6 returns exact once 1.001x. Compose job of run 51510111210 still running. Next: its rows, results, README, fix rows.
2026-12-24 04:49 UTC: Counted run 51510111210 at 884774e2c in progress (port and compose visits). HTTP/3 results section drafted locally. Next: rows, results, README cells, fix rows.
2026-12-24 04:40 UTC: Setup rows of both ways committed. Setup: port loses the frame on the wire at Wi-Fi loss (truncated, failed, not re-asked); Compose exact 56/56 but 1.616x its twin's bytes (old session keeps sending after the make-before-break re-ask, theory). Counted run 51510111210 at 884774e2c in progress. Next: its rows, results, README cells, fix rows for both.
2026-12-24 04:33 UTC: Setup run 51507813747: port drivers work (rows in docs/app/evidence/change-with-frame-on-wire/setup-16a68b815/); setup shows frame 19 lost at Wi-Fi loss (truncated, not re-asked). Counted run pushed at 884774e2c (queued behind setup's compose job). Next: read setup compose, then the counted run's rows, results section, README cells, fix row for the port's lost frame.
2026-12-24 04:18 UTC: Setup run 51506117454 failed at the visits (drivers not executable); fixed at 16a68b815 [setup], new setup run. Next: read it; then the counted run (push without [setup]).
2026-12-24 04:07 UTC: Drivers pushed at 1971d4c9a [setup]; setup run 51506117454 in progress. Next: read its jobs (port, compose), fix drivers if needed, then counted run.
2026-12-24 04:06 UTC: Page pre-registered at 8bbbe845c on claude/app-change-frame-owed (from claude/app-options). Next: drivers lab/app-change-frame/ + .github/workflows/app-change-frame.yml pushed with [setup], read the setup run, then the counted run (push without [setup]), rows into docs/app/evidence/change-with-frame-on-wire/, README cells. HTTP/3 cell settled from run 51294237620 rows (in_flight at 40/40, one GET, no retry).
2026-12-24 03:57 UTC: claimed. Next: the brief.

## Result

Done 2026-12-24. Android 16 emulator, a network change with a frame on the wire, page pushed at 8bbbe845c before the counted run 51510111210 (884774e2c); dbts_a1, the cut leg through a 4 844 kbit/s token bucket on the runner's loopback (stand-in: the part is TCP to a host relay; no time is a phone's).
- The port (c, and the part a/b share): Wi-Fi lost, the frame on the wire LOST 6 of 6 (failed as truncated, not asked again, view black; 1.000 bytes sent per byte of its twin, paid for nothing). Wi-Fi back: exact, once, 1.001.
- The WebView's HTTP/3 (e): read from run 51294237620: a body on the wire at 40 of 40 changes, moved, 0 of 600 frames wrong, nothing asked again (stand-in page).
- Compose (the no-web-view ways): exact 56 of 56 at both changes, 3 of 3 pairs, but 1.37-1.49 bytes sent per byte needed, the excess after Wi-Fi's return (theory: the old connection never closed).
- iOS: not possible on the simulator.
Fix rows appended with reviews: TRUNCATED-FRAME-OWED, OLD-SESSION-CLOSED. README cells moved in place, line doc updated. Draft PR 806 into claude/app-options.
Gate not run here: the container lacks the WASM client's build (gate.log); comment budget and line-doc size checked by hand; CI ran the drivers.
In plain words: Android's web view on HTTP/3 carried on; the kept page with a native part dropped the half-sent picture when Wi-Fi went and never asked again; the no-web-view app got every picture but downloaded ~40% of the series twice when Wi-Fi came back. Both are small fixes, queued.
