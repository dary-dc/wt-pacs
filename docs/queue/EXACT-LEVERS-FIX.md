state: done
started: 2026-12-04 12:10 UTC
heartbeat: 2026-12-04 12:29 UTC
by: AFk3tdnW
outputs: claude/exact-levers 5764d25db (afb5d5cbb summary.mjs and summaries; d7b4ca846 README and floors.py; 5764d25db docs/lines/client.md); docs/queue/EXACT-LEVERS.md's verdict corrected in place. No PR; for the next release, not merged.
## Resume

Done. Nothing left for this row. EXACT-LEVERS-FIX-REVIEW is due (blind: B1's rule applied to every lever alike; the cut loads' bounds from
the rows; the empty-queue floors re-derived; summary.mjs's new bound mutated). Gate --quick green at 5764d25db (716 s; skipped by the
gate, by name: ingest builds and numpy, the decoders' rebuild and absence checks (--quick), lavapipe, Firefox, nginx).

## Result

The review's B1, M1-M4 and N1 on `claude/exact-levers`, text and summary only, no rerun (scope as EXACT-LEVERS: one cloud host,
`dbts_b1` and its view Q 8 G 1, loopback and 18 Mbit/s 46 ms behind a 20 ms and an 800 ms queue, 640 presses; no phone, no loss cell).

* **B1**: the verdict rewritten with one rule for a view delay the exact frame buys, both readings side by side, the choice the owner's.
  As a cost: ~~the 38 400 B start ready on the short queue only~~ no lever shown ready (*Corrected by EXACT-LEVERS-FIX-2 (2026-12-04)*; the 38 400 B start on the short queue: press -708 ms [-916,-265], view at least +145 [-185,+305], n.s., not excluded), a trade
  on the deep one (-165 against +202 [+102,+596]); the pause a trade on the deep queue (-2308 against +369) and a loss on the short one
  (view at least +932). As Amendment 12's order: the pause and the 38 400 B start both ready. EXACT-RACE-RUN takes the set of the
  reading chosen; none chosen, the second, named and marked provisional. The warm decode is outside the rule (CPU at open, not bytes).
* **M1**: `summary.mjs` counts a load cut by its next jump at that jump, a lower bound, with a *cut* column (test added; 4 mutants
  killed: no bound, `>` for `>=`, the wrong next press, the bound not applied). Re-derived (*measured*, the committed rows): pause
  +932 [+666,+1123], 38 400 B +145, all three +208 [+120,+320]; ~~9~~ 8 of 50 first presses during cut at 20 ms, none elsewhere. Press 2
  during at 20 ms left out of the verdict.
* **M2**: the 800 ms row's 7.61 s named the full-queue bound; the empty-queue floor (`floors.py` now prints it, *derived*) 2.02 s during,
  1.89 s paused; base 4.27 s is 2.1x it, the pause 2.00 s, 1.06x its own: explained by the view's flow holding the queue.
* **M3**: press 1 during is at the jump (22-27 ms after it), press 2 after its first view frame (421-555 ms on the links, ~300 on loopback).
* **M4**: key to ask ~~96-109~~ 96-110 ms (links) and ~~121-139~~ 121-140 ms (loopback) on press 2 during, every arm, the pause's too: **not explained**; the
  likeliest place (the view worker busy with the refill) and the stamp that would show it named.
* **N1**: the warm tile's cost on the fill bounded on the links, +2 [-19,+40] and +13 [-44,+47] ms, 20 loads each.

**In plain words, for the owner.** The numbers of the lossless-button test were right; how they were read is now fixed. When the
lossless frame comes first, the view's other slices finish later, because both share one link. The first write-up called that a cost
for one change (pausing the view) and not for the other (a wider start for the lossless line); now one rule judges both, and you choose
it: if the view waiting is simply the order you already set (the lossless frame first), the pause and the wider start are both ready to be
on; if it counts as a cost, ~~only the wider start is, and only on links whose router keeps a short queue, while elsewhere each is a trade~~ none is shown ready yet, the wider start's cost to the view on a short queue being not ruled out (*Corrected by EXACT-LEVERS-FIX-2 (2026-12-04)*)
(on a deep queue the wider start saves 0.17 s on the press and the view ends 0.2 s later). Some loads were cut short by the next slice
change, so the view's delays are now written as "at least": the pause holds the view back at least 0.9 s on a short queue, all three
changes together at least 0.2 s. On the deep queue the lossless frame could arrive in 2.0 s if the queue were empty; it took 4.3 s during
a download and 2.0 s with the pause, which confirms that the view's own traffic in the queue is what the pause removes. A 0.1 s wait
between the key and the ask, when the press comes while the view is still arriving, is not explained yet.

**Owner decision**: is a view delay bought by the lossless frame a cost, or Amendment 12's order? (Recommended: the order, since you
decided the lossless frame comes first; then the pause and the 38 400 B start are ready to be on, the start's flag still yours, IWDEEP.)
