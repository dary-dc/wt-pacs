state: done
started: 2026-12-04 14:26 UTC
heartbeat: 2026-12-04 14:28 UTC
by: WRXARgRh
outputs: findings here (no blocker; m1; n1-n4); docs/lines/client.md on the ledger. Nothing merged, nothing pushed to claude/exact-levers (for the next release, not merged). Read: claude/exact-levers 2e5918039 (diff from 5764d25db), ledger docs/queue/EXACT-LEVERS.md and EXACT-LEVERS-FIX.md at 215e8bc68, docs/queue/EXACT-LEVERS-FIX-2.md at 341b7505a.
## Resume

Done. No blocker, so no fix row appended. The minor and nit findings below are for whoever next touches `lab/exact-levers/README.md` (none
blocks EXACT-RACE-RUN). The owner question EXACT-LEVERS-FIX asks is unchanged. Checks are commands over the committed rows, listed under Commands;
nothing committed by them.

## Result

Blind review of EXACT-LEVERS-FIX-2 (`claude/exact-levers` `2e5918039`): reading A's rule the same for every lever and every unresolved interval;
the test's new round mutated; nothing else reopened. Scope as EXACT-LEVERS: the 640 presses committed in `lab/exact-levers/rows/` (one 4-core cloud
container, headless Chromium on SwiftShader, `dbts_b1` and its view Q 8 G 1, loopback and an 18 Mbit/s relay at 46 ms behind a 20 ms and an 800 ms
queue; no phone, no loss cell, no ultrasound clip). Nothing rerun; the gate not rerun (the fix reports `--quick` green at `2e5918039`); here
`node --test lab/exact-levers/summary.test.mjs` passes 5 of 5 and `scripts/comment_budget.sh` is ok.

**What holds** (checked):

* **Reading A's rule, every lever, every unresolved interval** (*measured*, the three committed summaries, every *Δ view done* row read). The rule
  as now written: a resolved gain with a resolved cost is a trade; a gain whose cost interval is not excluded is not shown free; no resolved gain
  with a resolved cost is a loss. Applied: the 38 400 B start, 20 ms queue, gain -708 [-916, -265], cost at least +145 [-185, +305]: not shown
  free; 800 ms queue, -165 [-221, -152] against +202 [+102, +596]: a trade. The pause, 20 ms: no resolved gain (-24 [-277, +286]), at least +932
  [+666, +1123]: a loss; 800 ms, -2308 against +369 [+270, +682]: a trade. The warm decode: its press gains resolved on loopback and the deep
  queue, its fill cost +98 [-14, +172] on loopback not excluded: not shown free. All three, 20 ms: -1006 against at least +208 [+120, +320]: a
  trade. No interval in the summaries is judged otherwise: the at-rest view deltas carry no resolved cost for any lever; press 2 during on the
  20 ms queue is left out for every arm alike (the cut loads); on loopback no lever has both a resolved gain and an excluded cost. So "no lever
  shown ready" under reading A follows, and reading B is untouched.
* **The test's new round, mutated** (4 mutants of `boundCut`, run here): the round dropped from the load's key now fails the new test (4 of 5
  pass): the review's surviving mutant is killed. The other three are outside this brief (n4).
* **The summaries regenerate**: `node summary.mjs rows/<cell>.jsonl | diff - rows/<cell>.summary.md` is empty for all three cells, with the new link
  label (`linkLabel`). m1 (8 of 50 cut loads) matches the *cut* column (0, 1, 5, 1, 1 on the 20 ms queue's first press during).
* m3's three sentences are struck or corrected in place, with the fix's name, as the model asks.

**m1 (minor): the README's plain words cap a lower bound.** "on the short queue at least 0.15 s later, by an amount not pinned down (somewhere between
0.2 s sooner and 0.3 s later)": +145 [-185, +305] is the interval of a lower bound (one load cut, taken at its cut time), so the true delay is not
capped at 0.3 s, and "at least 0.15 s later" beside "0.2 s sooner" contradicts itself. Suggested: "on the short queue it may finish later too: the
test could only bound it from below, by a figure between 0.2 s sooner and 0.3 s later". The verdict does not move.

**n1:** `docs/queue/EXACT-LEVERS.md`'s verdict, after the strike, reads "no lever is shown ready (...), the 38 400 B start (press -165, view +202
[+102,+596]); the pause a trade ...": the deep queue's "a trade" for the start was lost with the struck text. **n2:** the same file's *costs* line
still reads "38 400 B +80 (n.s.)" unmarked, while the verdict and the README give the cut-load bound +145 (inherited from EXACT-LEVERS-FIX, outside
this brief). **n3:** "on either link" reads as the two relay links; the summaries say the same of loopback, so "on any cell" is exact. **n4**
(pre-existing, not reopened): with the arm dropped from `boundCut`'s load key, or the next press found by `order >` or `findLast`, the tests still
pass; the last two are equivalent while a load has two presses, the first is a gap only if a base load is ever cut.

Commands (from `claude/exact-levers`'s root, at `2e5918039`): `cd lab/exact-levers; for f in rows/*-1204.jsonl; do node summary.mjs $f | diff - ${f%.jsonl}.summary.md; done`
(the drops file has no summary); the mutants, one `sed` each on `summary.mjs`'s `load` key and `rows.find`, then `node --test summary.test.mjs`.

**In plain words, for the owner.** The second fix did what the review asked: every change to the lossless button is now judged by the same rule, and
under the reading where the view waiting for the lossless frame counts as a cost, none of the three is shown ready yet, because each one's cost to
the view is either real or not ruled out. Under the other reading, that the lossless frame first is simply the order you set, the pause and the
wider start remain ready to be on. I re-derived every one of those judgements from the test's own committed rows and found none that breaks the
rule; the counting code's new test now catches the mistake it used to miss. One sentence of the plain-words summary overstates what is known: it
says the wider start delays the view's other slices by at most 0.3 s on the short-queue link, when the test could only say "at least about this
much", so it may be more. That changes no decision. Your question from the earlier fix is still the one open: is the view's wait a cost, or your order?
