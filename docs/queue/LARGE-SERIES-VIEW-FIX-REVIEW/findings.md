# LARGE-SERIES-VIEW-FIX-REVIEW: PR 1116 holds

Blind review (this session wrote none of the work) of `claude/large-series-view-fix` `52d8dc48e9`, draft PR 1116 into
`claude/release-v0` (tip `c03da8432a`, an ancestor of the branch; merges clean), against the brief of
LARGE-SERIES-VIEW-FIX and `queue-measure-2026-12-22.md` §Reviews (code): claims rerun, mutants redone, nothing outside
the brief, the simpler form looked for. 2027-01-02.

## What changed

Three files: `client/view/controller.js` (+7 −5), its test (+50), `docs/lines/client.md` (the date and one row). Nothing
else. No flag, no default, no new export.

1. `wantOrder` with a direction: `ahead.shift()` / `behind.shift()` become two read indices `a`, `b`; the loop condition
   and the take-behind test read the same facts by index. This is the brief's simplest form; none simpler found.
2. `memoryWindow`: `Math.max(1, w)`; metadata without a size still gives `Infinity` (NaN branch untouched). It is the
   formula `docs/client/evidence/what-a-view-asks-for.md` already states, `W = min(n, max(W_min, ⌊M_v ÷ s_d⌋))`.

## Claims rerun (measured, Node 22.24, 4-core cloud container, functions only)

* Order unchanged: `differential.mjs` (here) imports the parent's `controller.js` (`claude/release-v0`) and the fix's and
  compares `wantOrder` on 20 000 seeded random cases (n 1–400, g ∈ {1,2,3,5,8,16}, toward ∈ {−1,0,1}, up to 12 random held
  groups, any c): **equal on all 20 000**. Independent of the PR's own copy of the old code (which I also checked is the
  parent's body verbatim, `AHEAD_PER_BEHIND` inlined as 4).
* Time, parent and fix interleaved, toward 1, c = n/2, three calls each: 50k frames parent 255/448/127 ms, fix
  20/15/29 ms; 200k frames parent 6256/1660/3792 ms, fix 86/67/71 ms. Throughput of one call, not a reader's wait.
* `memoryWindow({12000², 16 bit})`: parent 0, fix 1; the test's opening want is `[0]` under every preset.
* `node client/view/controller.test.mjs`: 87/87. `scripts/comment_budget.sh`: ok. CI on `52d8dc48e9`: gate (product),
  gate (lab), parts, deploy, gate-passed all success. The full `scripts/gate.sh` was not run here (CI's is the check).

## Mutants redone (each fails the suite)

| mutant | fails |
| --- | --- |
| index reads back to `shift()` | the new test, on time (6.8 s best of three) |
| `back <= owedBehind` (one more behind) | the new test on equality, and two existing order tests |
| ahead index not advanced | three tests (the order never ends) |
| `Math.max(1, w)` → `w` | the new window test |
| `Math.max(1, w)` → `Math.max(2, w)` | the new window test |

## Findings

No blocker. Minors (gathered at the end by the queue's rule; no fix row for them alone):

* **m1.** The 100 ms bound is wall time with about 1.3× margin here (67–86 ms); a slower or loaded CI runner could fail
  it with no regression. The quadratic code takes 1.6–6.8 s, so a bound of 1 s would still catch it with a 10× margin.
* **m2.** `docs/client/design.md` Rules (l. 52) says a frame leaves memory only over the byte budget; a frame larger than
  the budget is now held alone. One clause there ("at least one frame") would keep the rule true.

## Limits

Functions in Node on one cloud container; no series opened, no browser, no phone; the 12000² frame is a metadata
object, not a decoded frame (whether a tab can hold 275 MiB for it is not checked here). Random cases stop at n 400 and
12 held groups.

## For the owner

The two fixes do what the brief asked and nothing else: scrolling a very long series no longer spends seconds working
out which frames to ask for next (70 ms at 200 000 frames, was up to 6 s), and a single frame too big for the memory
budget is now shown instead of a blank view. The order of the frames asked for is exactly the same as before. It holds;
nothing was merged.
