# LINKS-FROM-RECORDINGS-REVIEW: findings

Blind review (§Reviews, `docs/queue-measure-2026-12-22.md`), 2026-12-26, of `claude/links-from-recordings` at `09bd9a1b3`
(PR 962, draft, into `claude/release-v0`), against its brief and the plan in `docs/queue/LINKS-FROM-RECORDINGS.md`.
Fixtures: this cloud container (4 cores), the recordings fetched by the branch's own `fetch.sh` (every SHA-256 matched).
Nothing timed here is quoted as a phone's or the lab host's.

## Checked and right

* **Pushed before the counted runs.** The protocol is in `74157dd66` (04:00:47 UTC); the rows first appear in `03369833e`
  (04:16:11). After `74157dd66` nothing in `lab/` changed but the README's one line and the rows; the page's §Protocol is
  unchanged but a link target.
* **The rows are what the page says.** All 24 rows (8 windows × 3 rounds) recomputed: delivered ÷ trace, worst bin, bins
  within 1, p99 lateness, sender reached, runs passed — every cell of the §Results relay table matches. The order in the rows
  is the seeded `random.Random(20261226 + round)` shuffle.
* **The behaviours reproduce.** `segments.py` over the four fetched traces gives the page's table exactly (lengths, means,
  steady windows and CoV, falls and rises, gaps and the three longest). The verdict's ratios (5.0× fall with the 345 ms gap
  and 3.7× rise in W2; LTE falls to 3.6×, rises to 5.3×) are in its `--json` output.
* **The 5G ↔ LTE figures reproduce.** `rate_log_steps.py --events` over the 16 driving logs: 5G → LTE p10 0.15, p50 0.84,
  p90 3.16 over 125, 45 falls ≥ 2×, 22 rises; LTE → 5G p50 0.88 over 122, 35 rises; cell alone p50 1.03 over 380.
* **Sources, verbatim.** The three licences (mahimahi `COPYING`, CellReplay `LICENSE`, the 5G dataset's `LICENSE`: GPL-3.0
  at the pinned commits); every CellReplay quote (§2, §3, Table 2, §5.3) found word for word in the NSDI 2025 paper; the 5G
  dataset's README quotes; `links-and-needs.md` at `7aa2cd56f`'s "not known from a source here" (§1 *Home Wi-Fi*), 99 ms,
  `Ttail` ≈ 11.5 s and ~260 ms.
* **Brief.** At most six (five); open recordings fetched by a pinned-hash script into an ignored folder, nothing committed;
  the five behaviours each named with its source or its synthetic lever; busy Wi-Fi's absence said, and no synthetic made
  without a cited figure (the brief's "from the cited figures"); no controller judged; the plain prose is there.
* **Gate.** This container stops at the gate's prerequisites as the worker's did (the WASM package is not built here);
  run by hand on `09bd9a1b3` and on it merged `--no-ff` onto `claude/release-v0` `2c2fc1849` (no conflict): comment
  budget ok, every line doc ≤ 12 288 bytes (`transport.md` 12 278), links 3 unresolved (the same three as the base), no
  personal path. CI on `09bd9a1b3`: gate (lab), parts, deploy success; gate (product) still running at 04:33.

## Blockers

**B1. "A change between 5G and LTE is not a fall" leaves out the base rate, and the reverse change.** In the same 16 logs,
a 2 s mean at least 2× below the 2 s before it, at a second with neither mode nor cell changing, is **14.1 %** of 26 943
seconds (M, this review, `rate_log_steps.py`'s `seconds()` and the page's rule); after 5G → LTE it is **36 %** (45 of 125),
and after **LTE → 5G 35 %** (43 of 122), which the page does not give; after a cell change alone 23 % (87 of 380). So in
this dataset a change of mode, either way, makes a 2× fall about 2.5 times as likely as an ordinary second — the opposite of
the headline's reading, and of the plain prose's "Surprisingly … leaves the speed about the same half the time". The p50s
are right; what they are taken to mean is not. A controller test that cites this page for "a mode change need not be
tested as a fall" would be built on it. Fix: give the base rate and both directions, restate the headline and the plain
prose from them (both directions disrupt the rate; a fall is likelier, not certain), scope unchanged.

**B2. The pass rule does not check what the page says it checks.** The page says a delivered recording is "within one
packet a 100 ms bin" (§The decision) and "delivers a recording's own rate exactly, bin by bin" (§Results); `relay_check.py`'s
`pass` checks the **total** within `bins` packets, not-`VOID`, and the sender's rate. Mutant (M, this review): binning every
arrival 50 ms late (`int((t + 0.05 - epoch) * 10)`) on W3 gives worst bin 208, 32 of 298 bins within one packet, and
**`pass: true`**; the half-rate mutant (`ms[::2]` given to the relay) fails as it should. The counted runs that passed have
worst bin 0–1, so W3, W4 and C50 hold under either reading; **C100 is 1 of 3, not 2 of 3**, by the page's own words (round 1
passed with worst bin 8, 97 of 99). The ceiling "between 50 and 100" stands. It blocks because the page's §Open makes this
script the decider for a stronger host or a batching relay, whose likeliest fault (late, in bursts, totals right) is the
one the rule lets pass. Fix: the pass rule as the page states it (every bin within one packet, plus the two others), its
test mutated both ways (a shift, a half rate), the registered rule's result kept as registered and the per-bin result beside
it (C100 1 of 3), as a dated correction — no rerun needed for the existing rows, which carry both fields.

## Minors (no fix row of their own; the fix row takes them as it passes)

* m1. §Results: "Run 2026-12-26 04:30–04:50 UTC" is after the row ended (04:23); the commits put the runs between
  04:00:47 and 04:16:11.
* m2. The LTE trace is named `lte-driving-2013` while the page says it was recorded in 2012: a name by its recording year.
* m3. §Results' theory that a flow near the link rate has a higher ceiling than the 1.2× open-loop sender is untested here;
  it stays labelled theory, as written. No action.

Ready to merge: no — B1 and B2 first (LINKS-FROM-RECORDINGS-FIX, then its review).
