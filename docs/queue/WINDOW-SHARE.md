state: done
started: 2026-12-18 14:42 UTC
heartbeat: 2026-12-18 17:07 UTC
by: G9iHpVge
outputs: claude/window-share 1f31db5b9, draft PR 573

## Timing rule (written 2026-12-18 14:58 UTC, ledger 3b092afb2, before any counted run; the first counted row 15:00)

Arms, interleaved by `lab/order.mjs`'s rotation each round: P, the release's tip (`claude/release-v0` at `262f2969b`); AA, P
again; B, this branch at `f9fda8f51`. One series per invocation, both each round: `dbts_b1-q8-g1` and `dbts_b1-q8-g8` (W = 15;
two groups at G 8, so nothing behind there by the rule, only the kept direction and the held groups). Form LTE of
`lab/window-v0/jump.mjs` (19 ms one way, 50 Mbit/s, 0.1 % loss, the userspace relay), default preset (nearby), page view.
Cells from frame 0: F300 and F40 (to the last frame and back, 300 and 40 ms after each frame is shown); L12 and L20 (six legs
of 12 and of 20 at 40 ms); STOP (to 24 at 40 ms, 3 s stopped, back to 0 at 40 ms). Ten rounds (0-9); a VOID or failed
visit is run again in a round after them and reported.
Metrics: a step's wait, input to `shown` (ms, the paint included); a leg, a run of steps one way (STOP's back leg starts after
the stop), its waits summed; per cell and arm the median over visits of each leg's sum, and the p90 of the steps' waits
pooled; the first picture (first `shown`, page clock); bytes server to client on the view port (the relay's counter).
Decision: B is worse on a leg or the first picture when median(B)/median(P) > 1 + max(0.10 for a leg, 0.05 for the
first picture; the AA arm's |median(AA)/median(P) − 1| in that cell and leg) and median(B) − median(P) > 30 ms
(`measurement-noise-floor.md`'s A/A floor). None worse: a tie or better, the row is done for the review. Any worse: blocked
with the number, for the owner. p90 and bytes reported, not decided on.
Design note: a turn of one step keeps the held groups first (no group fetched twice on a rock, `window.test.mjs`); the
brief's share alone refetched a group each step of a rock over a boundary at two groups.

## Resume

2026-12-18 16:44 UTC: 16:44 all 10 rounds pushed (300 visits, none void); summary: one leg past the rule (g8 STOP forward leg, B 1999 vs P 1812 ms, x1.103 > 1.100), where both builds send identical wants (same-wants.mjs). By the rule the row ends blocked for the owner. Gate running; then ask-model §15, design.md row, line doc, draft PR, done --state blocked.
2026-12-18 16:27 UTC: 16:26 rounds 0-7 of 10 pushed. Then: summary.mjs, ask-model.md §15, design.md row, gate, PR.
2026-12-18 16:07 UTC: 16:07 rounds 0-5 of 10 pushed (the 15:47 line's 0-5 was 0-3). Then: summary.mjs, ask-model.md §15, design.md row, gate, PR.
2026-12-18 15:47 UTC: 15:47 rounds 0-5 of 10 pushed. Then: summary.mjs, ask-model.md §15, design.md row, gate, PR.
2026-12-18 15:32 UTC: 15:32 rounds 0-2 of 10 pushed (about 10 min a round). Then: summary.mjs, ask-model.md §15, design.md row, gate, PR.
2026-12-18 15:12 UTC: 15:13 round 0 of 10 done (12 min a round, rows pushed to claude/window-share lab/window-share/rows/share.jsonl; the 15:30 in the line below meant 15:00). Then: summary.mjs, ask-model.md §15, design.md row, gate, PR.
2026-12-18 15:02 UTC: 15:30 counted runs started (rule in this file): /tmp/claude-0/runs.sh, rows to claude/window-share lab/window-share/rows/share.jsonl pushed each round; mutants all caught by controller.test.mjs. If this session ends: rebuild as ASK-CELLS notes (fetch_data dbts_b1, tools.sh, cargo build, demo-series.sh), trees parent=release-v0 262f2969b, B=f9fda8f51, rerun rounds after the last in share.jsonl (jq .round) with jump.mjs FIRST=k RUNS=1 per series.
2026-12-18 14:52 UTC: 76d3df34c on claude/window-share: wantOrder share (AHEAD_PER_BEHIND 3), direction kept, held groups first after a turn; unit tests pass. Next: mutants, then the timed rule in the status file, then jump.mjs cells (fixtures at /home/user/demo-series, parent tree /home/user/parent).
2026-12-18 14:42 UTC: claimed. Next: the brief.

## Decision on the blocked leg (2026-12-18 18:10 UTC, the deploy session, at the owner's word to analyse it and let the work go on)

**A tie; the row is done and WINDOW-SHARE-REVIEW may take it.** The rule is not changed: it stopped the row, and this says why
the number is not the build's. Re-read from `rows/share.jsonl` and re-run in node 22, apart from the builder's session:
* *Same wants (derived, re-run):* on that leg (G 8, 24 steps from frame 0) the release `262f2969b` and this build send the same
  24 want lists, byte for byte. The script can tell them apart: at G 1 the lists differ from the second step.
* *The number (measured):* medians P 1812, A/A 1894, B 1998 ms. Against P and A/A together, the same code, B is x1.062
  (permutation test, two-sided, p = 0.15); against P alone x1.103 (p = 0.016, uncorrected, one leg past the rule of 36 read).
* *The same 24 steps inside F40 (measured):* P 1938, A/A 1878, B 1850 ms, the other way.
Limits: one DBT volume, one emulated link, software decode, ten visits an arm. Same wants say nothing of the cost of computing
the order, which was not timed alone.

## Result

Blocked by its own rule, for the owner (since decided: the section above). Built on claude/window-share (1f31db5b9), draft PR 573 into claude/release-v0. `wantOrder` now keeps three groups ahead for each one behind once two steps agree. The direction holds through a stop and a one-step turn. After a turn the held groups go first, so a rock over a group boundary fetches nothing twice; that rule was added beyond the brief, and its reason is in the Timing rule above. Unit tests pass, the trace is re-recorded, and 7 mutants were all caught.
Timed (measured): 10 interleaved rounds, 300 visits, none void. Arms: the release at 262f2969b, A/A, this build. dbts_b1 at G 1 and G 8, LTE relay, W 15, five path cells (ask-model.md §15; rows in lab/window-share/rows/share.jsonl).
G 1: a tie or better on every leg. Up to 8 % less wait going back over the frames kept behind (STOP back leg 2149 -> 1971 ms), and 10-15 % fewer bytes on the leg and stop cells. First picture within 2 % everywhere.
Past the rule: G 8 STOP forward leg, 1812 -> 1999 ms (x1.103 against a limit of 1.100; A/A x1.045). Derived: both builds send identical wants on that leg (same-wants.mjs). The same 24 steps inside F40 went the other way (1938 -> 1850 ms).
Gate: everything passes except check_links, which fails on three links that are missing on the release tip too (logs in WINDOW-SHARE/).
Fixtures and limits: one DBT volume, one emulated link, one 4-core container with software decode and paint (about 70 ms a step, the floor of every wait), headless Chromium, no reader data.
In plain words: the window now keeps a quarter of its frames behind you, so scrolling back after reading forward or pausing is a little faster and fetches less. The one slower number comes from a forward scroll where both versions ask the server for exactly the same frames, so it is almost certainly noise. The rule written before the runs still stops the row there.
Owner: accept the change as a tie on that leg (WINDOW-SHARE-REVIEW can then merge it), or have it re-timed.
