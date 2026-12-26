state: done
started: 2026-12-26 18:42 UTC
heartbeat: 2026-12-26 18:59 UTC
by: DRDb2GL5
outputs: claude/defect-hunt-server-2 98d3f47c7, draft PR 1025; page docs/queue/DEFECT-HUNT-SERVER-2/page.md

## Resume

2026-12-26 18:55 UTC: at 0ee10678a: S4, A1 (admission), I5-I8, D1 tests pushed, each seen failing and fixed then reverted; next: write docs/queue/DEFECT-HUNT-SERVER-2/page.md on the ledger, line doc, gate, done
2026-12-26 18:52 UTC: at bb47122b8: S4 (server exact writes) + I5-I8, D1 (receiver, visit_devices) tests, all re-run failing here; next: A1 admission test (abandoned unproved dials make the server crowded, a 17th reader behind one address refused), then page.md
2026-12-26 18:49 UTC: S4 test pushed at a0706890d (exact writes unbounded, 64/64 held); 12-22 S1-S3/I1-I4 all fixed (PRs 620/621/636); a subagent reads ingest/common/carrier/deploy on claude/dhs2-ingest; next: server — admission, websocket, reports, restart
2026-12-26 18:43 UTC: claude/defect-hunt-server-2 created at f85ee6319 (no commits yet); next: re-check 12-22 server/ingest findings, read git diff aa8e4958e...f85ee6319 over server common ingest deploy
2026-12-26 18:42 UTC: claimed. Next: the brief.

## Result

Done 12-26: the 12-22 hunt's eleven defects are all fixed (PRs 620, 621, 636). Seven new defects were found, each held by an ignored failing test on `claude/defect-hunt-server-2` `98d3f47c7` (draft PR 1025 into `claude/release-gather-13`). Each test was seen failing, then passing under its smallest fix, and the fix was reverted.
S4 must-fix: beside an exact file, every exact ask's frame is read and held in a spawned write without bound. One session can grow the server's memory (64 of 64 held). The fix is to await before spawning past ASKS_AHEAD.
A1 should-fix: dials that never answer, from unproved addresses (32 of 64 places), make the server crowded, so readers behind one address are cut back to 16 again. The fix is to count only places whose handshake has completed toward "crowded".
I5 should-fix: a bundle short of frame digests is stored, and the series can never grow.
I7 should-fix: two receivers can open one root.
D1 should-fix: one oddly typed report stops `visit_devices.py`.
I6 low: waiting revisions are taken in name order (10 before 9).
I8 low: a failed undo hides the refusal's cause.
Suspicions are listed apart. Page: `docs/queue/DEFECT-HUNT-SERVER-2/page.md`.
The gate stopped at its prerequisites (no WASM build here). The server and receiver suites, the comment budget and the line-doc size check were run instead; CI did not run.
Gather 13 carries S4; the review appends the fix rows. No decision is asked of the owner.
