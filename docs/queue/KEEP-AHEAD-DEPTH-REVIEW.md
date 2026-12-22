state: done
started: 2026-12-22 18:40 UTC
heartbeat: 2026-12-22 18:45 UTC
by: bsoNrJyF
outputs: claude/work-ledger 1c9969689: docs/queue/KEEP-AHEAD-DEPTH-REVIEW/page.md; fix rows KEEP-AHEAD-DEPTH-FIX, RETURN-SEEN-WAIT

## Plan

*Decided by the brief:* blind (written by none of KEEP-AHEAD-DEPTH, `by: VUuvbdkU`), §Reviews for a measurement, an advocate for each K; not merged.
1. Order: the page's decision, outcomes and predictions at `c767208e5`/`7da6f9951` (and §7 at `7c30a56df`) before the first counted row's commit; the rig at counting = the rig the page pins.
2. Rows: `rows.jsonl`/`recheck.jsonl` are what the page says (arms, cells, rounds, seeded order, voids); summary recomputed by a script of my own, not `summary.py`; §6/§7/§8 numbers checked against it.
3. Rule applied as written (100 ms removed in a reader's case; no jump costs more than 50 ms; MB beside it); the "provisional" outcome Z checked.
4. Advocate per K (wider W, 2 s with stop K2S, capped-stop K2C, and any culled candidate: seconds of link, rest-under-size, one-direction): read each arm's patch/lever for a loss to its implementation (e.g. the stop's spare set, the far-jump cost while keeping); a loser is re-checked once by reading, not rerun unless cheap.
5. Claims inside fixtures (one series, one link, container, headless); public-repo hygiene, names (§Names), comment budget.
6. End: "ready to merge: claude/keep-ahead-depth, <commit>" or fix rows appended with reviews (this file's rule).
*Checked by:* my recompute script pushed with the result in `docs/queue/KEEP-AHEAD-DEPTH-REVIEW/`.

## Resume

2026-12-22 18:43 UTC: rows recomputed (all §6/§7.1 medians match); advocate findings drafted: one-way K culled on a wrong derivation, return wait without action, fast-mode cost = relay queue. Next: comment budget, design.md line, write findings, append fix rows
2026-12-22 18:40 UTC: claimed. Next: the brief.

## Result

Not ready to merge: `claude/keep-ahead-depth` 155ce6e33 (PR 656), reviewed blind with an advocate per K; findings `docs/queue/KEEP-AHEAD-DEPTH-REVIEW/page.md` (1c9969689).
Order met: decision, outcomes and predictions pushed 16:45 (c767208e5), 17 min before the first counted visit; the Run amendment (7da6f9951) pushed about 9 s after round 1 began (n1, no effect).
Rows (M, my own recompute.py): 240 + 96 visits, 3 void as stated; every §6 and §7.1 median, MB, slow-mode count and the §6 Fisher p 0.02 recompute exactly.
m2: §7.1's fast-mode "medians" are upper middles (K2S 697 vs 682); m3: pooled 29/48 leaves K2C out (with it 32/56, p 0.045). Neither moves the verdict.
m1 (D): the K arms' ~80 ms fast-mode jump cost is the relay's 100 ms standing queue that the BBR sender keeps full, a fixture, not K; scope to say so.
Advocates: W, WS/K2S (stop's reach, already re-checked as WC/K2C), K2C, frames/MB, rest-under-size: each lost to the link's queue or folded correctly.
B1: "K only while moving one way" was culled by "equals its parent K on every cell"; in JUMP the reader is still until the jump, so it would equal N there (T) and may pass §1. Owed one run.
B2: a return to a seen, cached frame waits 888 ms on the default against ~550 ms with K, marked "not diagnosed" with no action, against this file's rule.
Actions (appended, 1c9969689): KEEP-AHEAD-DEPTH-FIX (page corrected; the one-way K run once, with a jump-while-moving cell) and RETURN-SEEN-WAIT (diagnose and fix the return), each with its review.
Fixtures: as the page, dbts_b1-q8-g8 only, relay 20 Mbit/s 40 ms 170 packets, 4-vCPU container, headless Chromium, no phone. No gate run: no code changed by this review; comment budget ok on the branch.
Owner, in plain words: the measurement is honest and its numbers check out, and "keep nearby" remains the right default for now. But one option, downloading ahead only while the reader is scrolling one way, was dismissed on a mistaken argument and could get the scrolling gains without slowing a jump made from rest; it gets one fair run. Separately, going back to an already-seen image takes almost a second on today's setting, and that is now queued to be explained and fixed.
