# LIST-UNDER-CUBIC-REVIEW: findings

Blind review (§Reviews of `queue-measure-2026-12-22.md`) of `claude/list-under-cubic` at `ad46ded20`, draft PR 1041 into
`claude/list-in-the-product`, by a session that wrote none of it, 2026-12-27. Fixtures as the page's: one 4-core cloud
container, headless Chromium, userspace relay at 20 Mbit/s each way, 170-packet queue, no loss, r150, 600 × 50 000 B.

## What holds

* **Order (read).** The protocol `cc1a4388d` was committed 23:38:29 UTC; the first counted row is stamped 23:38:42.
* **The rows (derived, recomputed from `under-cubic-small.jsonl` by a script of this review's).** 36 visits, 12 an arm,
  none VOID, every one `dials` 1. Jump to frame 599, median: T 575.5 ms (562–595), B 487.5 (463–500), L 581 (541–599);
  B ÷ T 0.847, L ÷ T 1.010; B under T in 12 of 12 rounds, L in 6 of 12. Every L row has `query` `&list=1` and 600
  arrivals; every B row `boundAsks` true; every row `cubic-restart`. The page's table and test 2's failure reproduce.
* **The measure's correction (read).** SMALL's measure moved from the stop to the first step at `a5ae289b1` (23:40:17),
  after T's and B's round-0 rows and before any L row. Under the page's first measure every arm's median was 4 ms
  (a held frame: all three ratios 1.000), so L would have passed; the correction made L fail. It brings the test to the
  brief's words ("the r150 small-frame jump") and `list-small-jump.md`'s measure. Not a bias toward the outcome.
* **The verdict.** "By link only", provisional on the half test 1 and test 5 would have shown, is the brief's verdict
  for these tests as run; step 1 passes its one test, step 3 fails. The stop after set 1 is as pre-registered.
* **Arms at their best.** `bounded()` sets only the flag that gates the bound (`server.rs` `begin_after().filter(listed)`),
  so B is the bound alone. L ran the build as reviewed, with the walk's B1 in it, as the page says.
* **Code.** `--bound-asks`'s test passes; its mutant (the lever not read) fails it, 40 of 40 begun. Lib tests 216
  default and 242 with `lab-levers`; comment budget ok. The server change is lab-levers only, as the brief's "lab code"
  allows; `server/README.md`'s "Eleven" matches the struct's 11 flags.

## Blocker

**B1. The branch does not build on its target's tip.** `claude/list-in-the-product` moved to `13df05f20` (the build's fix,
`24bef4c60` on): `Planner.listed` is now derived, `self.wants > 0`, and the field is gone. Merged (`--no-ff`, the line
doc's conflict taken from the target), `cargo test --features lab-levers --lib` stops: `E0560: struct Planner has no
field named listed` at `Planner::bounded`. And `docs/lines/transport.md` conflicts. The rerun the fix review owes
(the amended brief: this page's sets 1–4 on the fixed tip) needs arm B, so it needs this. Fix: merge the target in,
restate the lab-only bound on the planner as the fix's shape allows (simplest: a lab-only flag that `listed()` reads),
the lever's test and mutant run again on the merged tree.

## Majors

**M1. "A frame written twice" (step 3's test) is not measured in the product.** The rig's `written` reads the server's
`session written` tally, which the product does not keep (`run.mjs` returns `[]` for a product arm: every row here). The
page measures "frames twice" as a frame *handed to the page* twice (`landed`), which the client dedupes. What the rows do
show (**derived**, the client's own `telemetry.arrivals`): bytes arrived ÷ bytes needed, median, T 1.075 (1.072–1.082),
B 1.068, L 1.000; the relay's server-to-client packets 23 154, 23 046 and 21 057. So today's asks and the bound alone
land 7 % of the series twice on this cell and the list none, which the page does not say. Fix: the page quotes bytes as
sent for each byte needed (the owner's rule of 12-23) for set 1, and names `telemetry.arrivals.bytes ÷ the series'
bytes` as test 4's measure of "written twice" before the rerun; `under_cubic.py` prints it. No new run.

## Minors (wording; the gathering row's)

* N1. The same commit `a5ae289b1` changes JUMPS's measure from "each step" to "the mean of its three", unmarked; mark it
  as the SMALL change is (set 4 not yet run, so no row is affected).
* N2. `under_cubic.py`'s `twice` is the page's `landed` count; after M1 its name should say what it counts.

## Ends

Not ready to merge. Fix rows LIST-UNDER-CUBIC-FIX and LIST-UNDER-CUBIC-FIX-REVIEW appended. The verdict (the switch stays
off) is unchanged by either finding: DEPLOY-WITH-LIST's (1) reads it as it stands.
