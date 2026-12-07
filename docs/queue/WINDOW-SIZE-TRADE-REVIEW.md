state: done
started: 2026-12-07 03:17 UTC
heartbeat: 2026-12-07 03:20 UTC
by: kovh4e8u
outputs: this file (findings); docs/queue-2026-11-30.md: WINDOW-SIZE-TRADE-FIX and -FIX-REVIEW appended (rows and briefs), PHONE-ROUND-PREP's needs wait on the re-review. Read: claude/window-size-trade fce672693 (all four commits from main ab2cc0fb0), the code at ab2cc0fb0, claude/revisit-cost's revisit-cost.md, claude/window-v1's window.md, ROUND2-MEMORY-READ. No merge, no PR, nothing pushed to the row's branch.
## Resume
Done. Next: WINDOW-SIZE-TRADE-FIX (another session), then WINDOW-SIZE-TRADE-FIX-REVIEW (a session that wrote neither).
## Findings

**Checked and holding** (each re-done here, not taken from the page):

* The summary: `node lab/window-size/summary.mjs lab/window-size/rows/cloud-2026-12-07.jsonl` reproduces
  `summary-2026-12-07.txt` byte for byte; 90 rows, 0 errors, 6 rounds x 3 G x 5 arms, all on 2026-12-07 01:57-02:28 UTC,
  after the protocol's commit 944612ae9 (01:52).
* The order: each round's five arms follow `lab/order.mjs`'s Williams rows (8 15 AA 30 50 / 50 30 AA 15 8 / ...), G nested in
  the round, as pre-registered. Six rounds of a five-arm square is a partial balance (a carryover-balanced odd square needs ten);
  the A/A bounds it, no finding.
* The code (*read*, ab2cc0fb0): `VIEW_MEMORY = 256 * 2 ** 20` (controller.js:7); `memoryWindow` (:59); `wantFrom` at G 1
  alternates c+d, c-d (:30); `nearestGroups` keeps max(2, floor(w/g)) groups (:39); the store's budget `max(budget, 2 * g)` at
  G > 1 (:128); the store evicts the frame farthest from `near` only past its budget (store.js `hold`). So §3's explanation of
  G 16's refuted prediction holds: at 35 the want is 32-47 and 48-49, 18 frames, and the budget of 32 keeps 18-31.
* §1.3's table re-derived (s_d = w x h x 2; floor of 256/512/1024/2048 MiB over s_d; whole-series bytes; level 5's 8 912 896
  samples): every cell matches. §1.4's derived readings (6 GB reads 4, 12 GB reads 8, the S23's 6.9 GiB reads 8) follow the quoted
  rule.
* Sources fetched 2026-12-07: W3C Device Memory (Discontinued Draft, 20 October 2026) §2's five sentences and §5's "rounded to a
  single significant bit": verbatim. blink-dev *Intent to Ship: Update Device Memory API limits* (Mon, 19 Jan 2026): "Android: 2,
  4, 8", "Others: 2, 4, 8, 16, 32", "Replacing the old values ...", "the upper bounds are not planned to be increased (yet) on
  Android ...", "Shipping on Android 146": verbatim. caniuse, lmkd and Chromium's oom.md not re-fetched (scope of this review).
* Cited internal numbers: revisit-cost.md §2 (claude/revisit-cost) paint 24-25 ms held, read 7-15, decode 227-252: match;
  ROUND2-MEMORY-READ items 2, 3, 5 (1.5 GB whole-series, kills at 7 591 and 6 185 MiB, swap 9 313 and 7 695, available 771 and
  1 256): match.
* Comment budget ok on lab/window-size; no test added, so nothing to mutate; docs and lab only, product unchanged (gate not owed).

**B1 (blocker): W 8 against W 15 is not distinguished by construction, yet the verdict, design.md's line and the owner's paragraph
say halving "changed nothing".** The one step back measured is d = 10. At G 1, W 15 holds 7 behind (28-34) and W 8 holds 3 or 4
(*derived*, §1.1 and the farthest-first eviction): 25 lies past both tails, so both arms must cost one decode, and they did (301 and
306 ms). At G 8 the floor of two groups makes W 8 and W 15 the same store (16 frames), as §3 itself notes. By the page's own §1.2
(*derived*), a step back of 4 to 7 slices is a paint (~25 ms) at W 15 and a decode (~300 ms on that host) at W 8. "Changed nothing
measurable" is true only of d = 10; "halving it changed nothing" in §5, in design.md §Open's new line ("W 8 changed nothing") and in
*In plain words* tells the owner a smaller window is free, which the page's theory contradicts. Fix: correct the three places in
place to say the cell could not tell W 8 from W 15 (d = 10 lies past both tails; at G 8 the two-group floor makes them one store),
and give the derived difference for d 4-7, labelled *derived*; no rerun needed (or a d = 5 cell, the fixer's choice, labelled).

**B2 (blocker): the rule's memory side rests on "by theory, never a kill", and the phone cell as written cannot test it.** §1.5's only
phone kills came with a *sliding* 256 MiB window (ROUND2-MEMORY-READ item 3: cell M's windows held 2-5x more than holding all 50,
dropped shared buffers no collection freed), while the 1.5 GB figure §1.6 leans on is a load that held the *whole* series, with
no slide. The phone cell (§4) adds W 63 = 1 GiB on `dbts_b1`, which is the whole 852 MB series again: nothing slides, so a pass
says nothing of a 1 GiB window that slides on a larger series, the case the rule creates on 8 and 12 GB phones. The page also does
not say that `main` has since changed the mechanism (design.md 2026-12-03 and `client/decode/frame-buffer.js` at ab2cc0fb0:
transferred `ArrayBuffer`s are the default, shared buffers only the lab's `pixels: "shared"` arm), which is the theory's real basis.
Fix: in §1.5-§1.6 and §5, state the kills' mechanism and that the default no longer uses it (cited), and scope "never a kill" as
*theory, not measured for a sliding window*; in §4 add a sliding arm the phone can run (e.g. W 30 on `dbts_b1` scrolled back and
forth over the whole series for several passes, renderer PSS and RSS + swap recorded each pass, and if a larger fixture exists, the
budget's 1 GiB sliding on it), with its prediction, pre-registered before any phone run.

**N1 (nit):** §1.2's "~134 ms a decode" and "three decoders decode ~22 a second" (*measured*, one phone) carry no pointer; their
source is `docs/design/window.md` §5 line 136 on `claude/window-v1`, not delivery.md §2 (which gives 48 and 173 ms). Add the pointer.
**N2 (nit):** §1.6's rule adds "the tail behind the reader at least one group", which `nearestGroups` does not do today (after a
forward walk it keeps the own group and the one ahead); §5 then calls the product change "a one-line rule" in `memoryWindow`. Say the
group clause is a second change, in `nearestGroups`, or drop it from the rule.

## Result
WINDOW-SIZE-TRADE-REVIEW done 2026-12-07: two blockers, fix loop appended (WINDOW-SIZE-TRADE-FIX, -FIX-REVIEW; PHONE-ROUND-PREP waits
on the re-review). The measurement itself holds: rows reproduce, order as pre-registered, code claims and quoted sources verified.
B1: "halving the window changed nothing" is an artefact of the one distance measured (10 slices, past both W 8's and W 15's tails);
by the page's own theory a step back of 4-7 slices costs ~0.3 s at W 8 and ~25 ms at W 15. B2: "never a kill" at 1 GiB is theory,
and the phone cell (W 63 = the whole series) cannot test a 1 GiB window that slides, the case behind round 2's kills; the cell gets a
sliding arm and the page cites main's move to transferred buffers. Nits: a missing pointer for 134 ms; the group clause is a second
code change. Fixtures and limits: as the row's (one 4-vCPU cloud host, software decode, one 50-slice volume); this review re-ran
only the summary, no cell.
For the owner: the measurement is sound, and its main finding stands: memory buys a stretch behind you where going back is instant,
and doubling today's 256 MB covered every step measured. Two sentences overreach. "Halving the memory changed nothing" only means the
test stepped back 10 slices, farther than either size reaches; a shorter step back would feel the smaller window. And "a 1 GB window
never gets the tab killed" is a prediction: the phone kills we saw came from a window sliding along a series, and the planned phone
test holds the whole series without sliding, so it gets a sliding case before it runs. No decision for you yet.
