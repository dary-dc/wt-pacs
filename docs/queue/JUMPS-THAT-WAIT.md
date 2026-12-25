state: done
started: 2026-12-25 20:30 UTC
heartbeat: 2026-12-25 20:42 UTC
by: hEn55vsJ
outputs: claude/jumps-that-wait 859156ada, PR 919; page docs/queue/JUMPS-THAT-WAIT/page.md

## Resume

2026-12-25 20:41 UTC: Code done: claude/jumps-that-wait 859156ada, draft PR 919 into claude/release-v0 (schema 7 where, jumps.py, pauses.py fix); gate stopped at prerequisites (WASM pkg unbuilt), parts run by hand. Next: docs/queue/JUMPS-THAT-WAIT/page.md with the theory table (fill times by series and link) and visits needed, then ledger.py done.
2026-12-25 20:34 UTC: Code pushed: claude/jumps-that-wait 58a46e2f4 (schema 7, step's 4th element where: 0 held, 1 unheld in the opening fill, 2 after; tests mutated). Next: gate (scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/JUMPS-THAT-WAIT/gate.log), page.md with theory (4) and visit count, draft PR into claude/release-v0.
2026-12-25 20:31 UTC: Read telemetry.js schema 6: steps [ms,frame,ms] hold the wait, not whether held; fillMs is on the dial's clock, steps on the module's, no offset in the report: (1) answered no. Next: (3) a per-step field on claude/jumps-that-wait from claude/release-v0, and page.md with (4) theory.
2026-12-25 20:30 UTC: claimed. Next: the brief.

## Result

Done 12-25. Page: `docs/queue/JUMPS-THAT-WAIT/page.md` on this branch. Everything there is read, derived or theory; nothing was measured and no real report was read.
(1) Schema 6 cannot answer. Steps hold the wait but not whether the frame was held, and `fillMs` is on the dial's clock while the steps are on the page's, with no offset in the report.
(3) Built: draft PR 919, `claude/jumps-that-wait` `859156ada` into `claude/release-v0`. Schema 7 adds a fourth element to each step, `where`: 0 held, 1 not held during the opening fill, 2 not held after it. It costs about 2 bytes a step, about 880 steps fit in 16 KiB, and it adds no timer. `lab/visit-report/jumps.py` reads it, and `pauses.py` now reads steps of four. Every new test was mutated and seen to fail.
Gate: stopped at its prerequisites because the WASM client is not built here. Run by hand instead: the client's node tests, the visit-report tests, `cargo test reports`, the comment budget and the line-doc size. The browser steps did not run, and CI did not run.
(4) Theory: the opening fill takes 0.2–3 s on view frames and 1–15 s on exact frames across `link-conditions.md`. Four of the five DBT series are larger than nearby's window: `dbts_b1` holds 15 of 50, and only `dbts_a1` fits. So jumps after the fill can wait in them too.
Minors for write-ahead.md's review, no fix row: §5's "56 frames of 2.15 MB, 48 s at r150" mixes two series (a window's fill is about 13 s), and "every jump is held" holds only for `dbts_a1`.
Owed: PR 919's review (JUMPS-THAT-WAIT-REVIEW), then about 30 or more real visits under nearby, read by `jumps.py` and bootstrapped by visit.
Owner: whether the consent words must name `where`. Proposed no, since it describes the page's loading, not the reader.
