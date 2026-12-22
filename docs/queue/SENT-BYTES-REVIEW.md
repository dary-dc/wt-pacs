state: done
started: 2026-12-22 17:03 UTC
heartbeat: 2026-12-22 17:08 UTC
by: KWitcmSx
outputs: findings docs/queue/SENT-BYTES-REVIEW/findings.md (faab2aedd); PR 633 reviewed at 79fb22b18, not merged; SENT-BYTES-PAGE-FIX appended

## Plan
Blind review of SENT-BYTES (`claude/sent-bytes` 79fb22b18, PR 633), §Reviews of `queue-measure-2026-12-22.md`; nothing merged.
1. Order: the page's commits (cb774ec28, 81fd58b36) against the counted run 51092858650's head and start (GitHub API).
2. Rows are what the page says: forms, arms, rounds, order seeded, timeouts as amended; misses and VOIDs counted.
3. Recompute every number the page, design.md and the Result quote (ratios, CPU, F/G/J, the 29 % jump excess) from the raw jsonl, independently of summary.py/analyse.py.
4. Claims inside fixtures (runners, 150 ms, 20 Mbit/s, no random loss); any arm below its best (window, bound, burst settings).
5. Code: rig tests rerun; mutants redone on the count check and server counts; nothing outside the brief changed (diff vs 0636d2d87; no server/src); a simpler form looked for; comment budget.
Ends "ready to merge: claude/sent-bytes, <commit>" or SENT-BYTES-FIX's rows re-pointed per the fix loop (SENT-BYTES-FIX exists already: blockers go into a new fix row pair only if they are the review's, not SENT-BYTES-FIX's).
Findings: `docs/queue/SENT-BYTES-REVIEW/findings.md`.

## Resume

2026-12-22 17:06 UTC: order checked (81fd58b36 pushed 15:14:22, counted run 15:14:42); every table number recomputed from rows (all match); 12/13 mutants killed; B1 candidate: 40 ms overflow dropped from design.md. Next: gate --quick --no-browser, findings.md
2026-12-22 17:04 UTC: plan pushed; next: run order via API, recompute from rows, rig tests and mutants
2026-12-22 17:03 UTC: claimed. Next: the brief.

## Result

Done 2026-12-22: blind review of SENT-BYTES (`claude/sent-bytes` 79fb22b18, PR 633); not merged; findings `docs/queue/SENT-BYTES-REVIEW/findings.md`.
Holds: the page with the pilot's timeouts (81fd58b36) pushed 15:14:22, the counted run 51092858650 started 15:14:42; all 720 rows name it; protocol unchanged after it. Every number in §9's two tables, P2, P3, P10 and the jump's duplicate frames recomputed from the raw rows with my own script: all match but one rounding (m1). Count check worst 0.004 %; busiest core ≤ 0.16. 23 tests pass; 12 of 13 mutants killed (m6). No product code changed; workflow pinned, contents: read, own branch only.
B1 (blocker): design.md now says `bbr` costs "none at 40 ms" and drops the measured line it replaced; the page reads the transports page's c40 median (1.00) as no overflow. Its rows (measured, recomputed): at c40, 6 of 20 WT plain visits, 5 of 20 WT′, 4 of 20 H3 send about twice what crosses (up to 2.00–2.09); WS and H2 none.
M1: P7 labelled held though its own test ("F, J, G tie | either missed") is refuted (favourably: better). m1–m6 minor.
Appended SENT-BYTES-PAGE-FIX and its review (page and design.md only, no run); SENT-BYTES-FIX and PHONE-CONTROLLER-CELL re-pointed to that review.
Fixtures: GitHub ubuntu-24.04 runners, headless Chrome, dbts_b1 HTJ2K, 20 Mbit/s, 150 ms, tail drop 100/400 ms, no random loss. Gate: --quick --no-browser stops at its prerequisites here (WASM package missing), log beside the findings.
For the owner, in plain words: the measurement itself is sound — the server's quinn sender really does send about twice what a 150 ms link carries, on both link models, and bbr-bound halves it. What is wrong is one sentence in the transport design: it says the waste is absent at 40 ms, but the earlier run shows a quarter to a third of the QUIC visits at 40 ms doubling their bytes too. That makes the default you are asked to decide on look cheaper than it is, so the page is corrected before it merges; nothing needs to be rerun.
