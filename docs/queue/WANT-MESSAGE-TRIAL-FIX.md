state: done
started: 2026-12-24 06:22 UTC
heartbeat: 2026-12-24 08:50 UTC
by: Jaim7n23
outputs: claude/want-message-trial, 06a6d5dcc, PR 812

## Resume

2026-12-24 08:49 UTC: 08:49 UTC: results and verdict pushed at b7f2f9de9 (C+ x 1.000-1.010, C lost to its build); next: gate, line doc, PR 812 body, done
2026-12-24 08:48 UTC: 08:48 UTC: 64 rows pushed at 259c87c85; next: summary, results and verdict in the page, gate, line doc, PR 812, done
2026-12-24 08:19 UTC: 08:19 UTC: rounds 1-3 going (44 of 64), rows pushed at a98ed2f0d; next: rows, summary, results, verdict, gate, line doc, PR 812
2026-12-24 08:00 UTC: 08:00 UTC: rounds 1-3 going (30 of 64), rows pushed at 96c62da75; next: rows, summary, results, verdict, gate, line doc, PR 812
2026-12-24 07:39 UTC: 07:42 UTC (the times in the four lines above ran ahead by about 50 min): the run was cut at 22 visits by the session's background limit; round 0 kept, round 1's 6 set aside in best-cut.jsonl at 85a9df47c; rerunning rounds 1-3 (FIRST=1 RUNS=3); next: rows, summary, results, verdict, gate, line doc, PR 812
2026-12-24 07:39 UTC: 08:58 UTC: counted run going (22 of 64), rows pushed at 9e3b61549; next: rows, summary, results, verdict, gate, line doc, PR 812
2026-12-24 07:20 UTC: 08:32 UTC: counted run going (19 of 64), rows pushed at b48430753; next: rows, summary, results, verdict, gate, line doc, PR 812
2026-12-24 07:05 UTC: 08:12 UTC: counted run going (round 0 of 4), rows pushed at c5c6a3f6f; next: rows, summary, results, verdict, gate, line doc, PR 812
2026-12-24 06:55 UTC: 08:00 UTC: counted run started at 6a8288600 (64 visits, ~80 min) to lab/want-message/rows/best.jsonl; windows r40 162500, r150 1750000 (amendment at 5eb6b7e7e). Resume a cut run with FIRST=<round> per README; next: commit rows as they land, summary, results, verdict, gate, line doc, PR 812
2026-12-24 06:44 UTC: 07:35 UTC: smoke: the derived window (437 500 B) made A+ SCROLL r150 4.2x slower than A; calibrating the window (A+ only, set aside) with scratch calib.sh; next: amend the addendum with the window chosen, push, counted run to lab/want-message/rows/best.jsonl
2026-12-24 06:31 UTC: 07:05 UTC: client change pushed at c0e6b6145 (tested, mutated); next: rig's four arms (A, C, C+, A+; lever servers per link), smoke, counted run
2026-12-24 06:27 UTC: 06:50 UTC: addendum pushed at 788041104 (C+ = --send-window-bytes 162500/437500 + client leaves arrived heads out; A+); next: the client change, its tests, the rig's four arms, smoke, counted run
2026-12-24 06:22 UTC: 06:25 UTC: claimed; reading the rig (lab/want-message/run.mjs), the client's sendWant/ranges and the server's send-window levers; next: the addendum, pushed before runs
2026-12-24 06:22 UTC: claimed. Next: the brief.

## Result

Done: B1, M1 and m1–m3 closed on `claude/want-message-trial` (PR 812 updated); page `docs/transport/evidence/want-on-the-wire.md` §Addendum, pre-registered at 788041104, its r150 window amended at 5eb6b7e7e before the counted rows (the derived 437 500 B made A+ 4.2 × slower; calibrated to 1 750 000 B, r40 kept at 162 500 B).
C+ = C with `--send-window-bytes` and the client leaving out of the want the frames whose head has arrived (+5 session lines, kept owed; `ranges` tested, its unreachable direction check removed). Each new line mutated and seen to fail, but for the `"lessArriving"` switch's always-on mutant, which no test kills.
Measured (64 visits, rows at 259c87c85, interleaved, none failed or VOID; a first start cut at 22 visits, round 1's six set aside): C+ wrote 1.000–1.010 × the bytes needed (medians, 3 frames twice in 16 visits, all r150) against C's 1.46–1.52 ×, in A+'s time (C+/A+ 1.000–1.050), no step over 3 s.
Verdict: C+ within §7's bound (1.05 / 1.17) in every cell, so C lost to its build; the verdict and plain words corrected in place. A+ against A: within 10 % on three cells, +14.5 % on r150's scroll (the window's own cost). The two changes ran together: which did the work is not separated.
M1: the page now says what the rows show (66 of C's 640 moving steps over 3 s, 9.4–13.1 MB written twice a burst) and leaves the cause unseparated.
Fixtures and limits: 50 frames at `dbts_b1`'s sizes as padded 16×16 HTJ2K (trivial decode, groups of one), userspace relay at 20 Mbit/s, 40 and 150 ms, no loss; headless Chromium in one 4-core cloud container, times between interleaved arms only; nearby preset; RETURN and SCROLL only; the window set by one calibration visit each; why r150 needs about 4 × its BDP is not known.
Gate: stops at its prerequisites here (no wasm-pack, nothing installed); comment budget, ts tests and build pin, downloader/consumer/cache/controller tests, type-check, line-doc size on a scratch merge onto claude/release-v0 pass; links: 3 unresolved, the same 3 before this row (gate log on the ledger).
Nothing to fix in the product: C and C+ are lab-only behind their key and feature; nothing ships the waste.
In plain words: the one-message idea first looked wasteful, but that was our build. Fixed in two small ways it sent each image once and was as fast as today's messages under the same server setting, a setting that slows the slower link's scroll by about a seventh.
Owner decision: whether the team reopens the messages proposal's C, now that §7's reason for withdrawing it does not hold at its best (its cost: +50 client lines and a bounded send window).
