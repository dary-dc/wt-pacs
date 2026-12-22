state: done
started: 2026-12-22 20:53 UTC
heartbeat: 2026-12-22 21:07 UTC
by: 786Aun1T
outputs: findings docs/queue/KEEP-SET-BESIDE-ORDER-REVIEW/findings.md and gate.log on claude/work-ledger; PR 666 at d7fcae08b ready to merge, not merged

## Plan
Blind review (§Reviews) of PR 666, `claude/keep-set-beside-order` `d7fcae08b` against its brief, the queue's rules and `CLAUDE.md`.
1. Measurement: page `2fbf32930` pushed before the first counted row; the rows are the arms, seeds and rounds the page names; owed and
   the `serveKept` share recomputed from the raw rows independently of `read.py`; the verdict read by the page's own decision rule;
   claims inside the fixtures; neither arm below its best.
2. Code: the diff from `170fe89bb` holds only option (a), S15 and the docs it owes; S1–S15 rerun here; S15 fails on the parent; the three
   mutants redone and one more of my own; the simpler form looked for.
3. Findings in `docs/queue/KEEP-SET-BESIDE-ORDER-REVIEW/findings.md`: blockers become fix rows (or fold into KEEP-SET-BESIDE-ORDER-FIX,
   which already branches from this one); none: "ready to merge: branch, commit". Not merged.

## Resume

2026-12-22 20:53 UTC: claimed. Next: the brief.

## Result

Done. Blind review of PR 666 (`claude/keep-set-beside-order` at `d7fcae08b`): no blocker. ready to merge: claude/keep-set-beside-order, d7fcae08b (not merged here; the row says not merged).
Measurement: protocol `2fbf32930` committed 20:23, before the counted rows (`3642ee3a3`, 20:43); the run's arm order is the seeded one for all 24 runs; owed and the `serveKept` share recomputed per row with my own reader match `read.txt` and §11.18 (reopen 808 216 → 115 495 looks, 22.4 → 15.4 %); the slowdown rule met by no cell; the verdict ("(a) not enough") is the protocol's.
Code: S1–S15, consumer and cache tests rerun green; S15 fails on the parent; the row's mutants redone (no stop, no sort, no in-hand merge, left frame not put back or put back at the end) each fail; one of mine fails, one survives (m2). Order-equivalence with the parent read and sound. Nothing outside the brief in code.
Minor m1–m4 for KEEP-SET-BESIDE-ORDER-FIX: the refuted `owed` prediction (14.3 %, not ≤ 5 %) unnamed in §11.18; the `keptForWant` order term untested; a filter with a side effect; a line-doc rewording. `docs/queue/KEEP-SET-BESIDE-ORDER-REVIEW/findings.md`.
Gate: `--quick` stops at its prerequisite (the WASM client not built here); comment budget, personal paths, the client transport tests run by hand, green; links the parent's same 3 (`gate.log`).
Limits: the row's fixture only (one 600-frame 512² 12-bit lossless HTJ2K CT-like series, loopback, 4-core container, headless Chromium); counts between arms on one machine, no phone time.
For the owner: the change makes the downloader, on a second visit, look only at the next few stored frames instead of the whole series each time; I rechecked every number from the raw rows, broke the code seven ways, and found it correct and no slower. It did not reach its own target, which the row said plainly; the next row (already queued) finds what is left. Four small points go to that row.
