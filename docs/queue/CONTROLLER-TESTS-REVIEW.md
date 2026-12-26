state: done
started: 2026-12-26 05:24 UTC
heartbeat: 2026-12-26 05:29 UTC
by: KZ2LrhSE
outputs: docs/queue/CONTROLLER-TESTS-REVIEW/findings.md (ledger da61d9b6b); PR 964 reviewed at c28cac7a0, not merged; fix rows appended

## Plan

Blind review (§Reviews) of CONTROLLER-TESTS: `claude/controller-tests` c28cac7a0, PR 964; not merged (the row's line says so).
Checks, simplest first: (1) the protocol page pushed before the first counted run (9de6bb596, b18bb562d against the rows' first timestamp); what b18bb562d amended and whether it changes a registered verdict;
(2) the rows are what the page says (108 visits, arms, links, seeded interleave); (3) every quoted figure recomputed from `rows-2026-12-26.jsonl` by an independent script, and `summary.py` rerun against `summary-2026-12-26.txt`;
(4) the claims stay inside the fixtures (container, relay ≤ 50 Mbit/s, headless Chromium, no phone time); (5) any arm below its best (bbr/cubic flags, the losing-arm check); (6) code: tests rerun, mutants redone, nothing outside the brief changed, simpler form looked for.
No rerun of the counted visits (the host is a container, ~25 min; only if a figure cannot be recomputed). Output: `docs/queue/CONTROLLER-TESTS-REVIEW/findings.md` on the ledger, ending "ready to merge: branch, commit" or fix rows appended to the queue file.

## Resume

2026-12-26 05:27 UTC: 06:00 tests rerun (pass), 10 mutants redone (5 survive, on registered bounds); B1 bytes denominator, B2 K2 at host ceiling drafted; next: link check base vs branch, comment budget, findings.md, fix rows
2026-12-26 05:26 UTC: 05:45 rows recomputed (medians match summary); two candidate blockers (bytes denominator differs by arm; K01/K1-B fills at a host ceiling); next: code tests and mutants, design.md diff, findings.md
2026-12-26 05:24 UTC: claimed. Next: the brief.

## Result

Done 2026-12-26: blind review of `claude/controller-tests` c28cac7a0 (draft PR 964). Not merged. Findings: `docs/queue/CONTROLLER-TESTS-REVIEW/findings.md`, with its recompute script beside it.
Holds: the protocol (9de6bb596, amended b18bb562d) predates the first counted visit (04:58:26). There are 108 rows as described, none VOID. `summary.py` reproduces its summary byte for byte, an independent recompute gives the same medians and verdicts, the tests pass, and there are no new unresolved links.
B1: bytes sent ÷ needed divides by the frames each arm's viewer received, which differ by arm (DEEP18: C 26 frames, B 16–17, same 10-frame window). On DEEP18 C sent 15.1 MB to B's 8.3 MB (×1.81), yet the page shows 1.26 against 1.09. Behind deep buffers, C's stale frames are counted as need. Fix from the rows: one denominator per cell (the window's frames).
B2: K01 (both arms) and K1's B fill at the same ~36–41 Mbit/s on a nominal 103 Mbit/s link, a host ceiling. So "a tie with BBR at 0.1 %" and "BBR ×7.6 faster at 1 %" are read at it. The fast-side refutation of K2 at 0.1 % stands. Fix: name the ceiling, restate those claims as bounds, and add one lossless 103 Mbit/s control cell.
Minor m1–m5 (P cells count the exact frame in sent only; five threshold mutants survive; the P cell is not a jump; the harness copies ranked-deep-cause's; the tally mixes flows) go to the gathering row.
Fix rows appended: CONTROLLER-TESTS-FIX, CONTROLLER-TESTS-FIX-REVIEW.
In plain words: the run is sound and its wait verdicts stand. Behind a deep buffer, Cubic wasted up to 1.8× BBR's bytes, not the "1.3 against 1.2" shown. The 1-in-1000 tie and the 7.6× figure were measured at this machine's own speed limit, so they are bounds.
