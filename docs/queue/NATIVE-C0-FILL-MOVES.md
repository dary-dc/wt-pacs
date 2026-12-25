state: done
started: 2026-12-25 00:32 UTC
heartbeat: 2026-12-25 02:54 UTC
by: bqkTLNuJ
outputs: claude/native-c0-fill-moves, 945019754, PR 860

## Resume

2026-12-25 02:53 UTC: Results + verdict pushed bc3d02eee (server's BBR patch ad291e2c1 is the cause; C0 fill rounds return via phone.py --fill-arms). Next: line doc (trim to <=12288 B), Sitting 3 page on ledger (command, ~106 min, 2.0-2.8 GB), draft PR into claude/native-keep-alive-late-route, ledger done.
2026-12-25 02:28 UTC: Attempt 2 (CI run 51696963328 at ef3865af5) still in its 20 rounds at 02:30; same next steps.
2026-12-25 01:58 UTC: Attempt 2 (CI run 51696963328 at ef3865af5) still in its 20 rounds at 02:00 (deaths at 120 s make it long); same next steps.
2026-12-25 01:29 UTC: Attempt 2 (CI run 51696963328 at ef3865af5) still in its 20 rounds at 01:30; same next steps.
2026-12-25 01:10 UTC: Attempt 2 (CI run 51696963328 at ef3865af5) in its 20 rounds; same next steps: download artifact c0-fill-moves, commit rows, results + verdict, line doc, draft PR.
2026-12-25 00:50 UTC: Attempt 1 (CI 51695380216) stopped at run 2 (server port still held; nflog batched): fixed in ef3865af5, page amended before the counted run, attempt-1 rows in lab/switch-client/rows/2026-12-25-c0-fill-moves/attempt-1. Attempt 2: CI run 51696963328 at ef3865af5. Next: download artifact c0-fill-moves, commit rows (tar run dirs), results + verdict per the page's tables, line doc, draft PR into claude/native-keep-alive-late-route.
2026-12-25 00:38 UTC: Pre-registered b22b2cdf4 (docs/native/evidence/c0-fill-moves.md), workflow 75611048d pushed: CI run 51695380216 (c0-fill-moves.yml, 100 runs, up to ~5 h). Next: when it ends, gh api repos/dary-dc/wt-pacs/actions/runs/51695380216/artifacts, download c0-fill-moves, commit to lab/switch-client/rows/2026-12-25-c0-fill-moves/ (pcaps/runs tarred), results + verdict per the page's tables, then the line doc, draft PR into claude/native-keep-alive-late-route. Local gate cannot run (no WASM pkg); python tests and comment budget ran green.
2026-12-25 00:32 UTC: claimed. Next: the brief.

## Result

Done. `claude/native-c0-fill-moves` 945019754, draft PR 860 into `claude/native-keep-alive-late-route`; page `docs/native/evidence/c0-fill-moves.md`, pre-registered b22b2cdf4 (amended before the counted run, ef3865af5).
Measured, CI run 51696963328, 100 runs, five builds interleaved on one runner (AMD EPYC, 4 cores, under 13 % busy): C0's fill done in 2/20 at b76b09bcc (12-22's deaths reproduced, so not the runner), 20/20 at b231eb140; old client + new server 20/20, new client + old server 3/20; new server without quinn-proto's bbr-min-rtt-from-start (ad291e2c1) 0/20.
Verdict: the server's BBR patch moves C0, not the client (my theory's prediction missed). From the client's side: dying runs never sent from cell; moving runs sent first, 23-28 ms or 82-96 ms after Wi-Fi lost, the server answering one cell round trip (80.5 ms) later. Why the patch does it is theory (the server sending at full rate leaves the client something to send).
Consequence, pre-registered: N's fill rounds run C0 again: phone.py --fill-arms D1,E-os,C0 (tested, mutated); Sitting 3 corrected on the ledger (f5c0dff6a): 84 cycles, about 106 min, 2.0-2.8 GB; the server N runs must carry the patch.
Attempt 1 (CI 51695380216) stopped at run 2 (server port still held; batched nflog timestamps): fixed, rows kept, not counted.
Limits: netem emulation, loss 0, one runner; no time is a phone's. Local gate not runnable (no WASM pkg); Python tests and the comment budget ran; CI reads the rest.
