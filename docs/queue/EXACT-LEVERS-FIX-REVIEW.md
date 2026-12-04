state: done
started: 2026-12-04 13:08 UTC
heartbeat: 2026-12-04 13:08 UTC
by: T3wr3mEi
outputs: findings here (one blocker B1; m1-m3; n1-n2); EXACT-LEVERS-FIX-2 and -FIX-2-REVIEW appended to docs/queue-2026-11-30.md; nothing merged, nothing pushed to claude/exact-levers. Read: claude/exact-levers 5764d25db (diff from 931d6d89d), its rows as committed, docs/queue/EXACT-LEVERS.md and EXACT-LEVERS-FIX.md at the ledger's 43f2da5ef.
## Resume

Done. EXACT-LEVERS-FIX-2 is due (text and one test only; no rerun asked). The checks below are scripts of a few lines over the committed rows,
not committed; each is named under its finding.

## Result

Blind review of EXACT-LEVERS-FIX (`claude/exact-levers` `5764d25db`): B1's rule applied to every lever alike, the cut loads' bounds from the
rows, the empty-queue floors re-derived, `summary.mjs`'s new bound mutated. Scope as EXACT-LEVERS: the 640 presses committed in
`lab/exact-levers/rows/` (one 4-core cloud container, `dbts_b1` and its view Q 8 G 1, loopback and an 18 Mbit/s relay at 46 ms with a 20 ms and
an 800 ms queue; no phone, no loss cell); nothing rerun, the gate not rerun (the fix reports `--quick` green; `node --test summary.test.mjs`
passes here, 4 of 4, and the comment budget holds).

**What holds** (checked):

* **The cut loads' bounds** (*measured*, the committed rows): `node summary.mjs` on each rows file reproduces every number of the committed
  summaries (the link column aside, n2): first press during on the 20 ms queue, view done pause **+932 [+666, +1123]**, 38 400 B **+145
  [-185, +305]**, all three **+208 [+120, +320]**, warm tile +7 [-170, +202]; the 800 ms queue and loopback cut no load. The bound is right in
  kind: `viewDoneMs` is the last view frame's time minus the jump's (`run.mjs` counts frames in `[step, next step)`), so the next jump's
  step minus this one's is an upper limit of what was seen and a lower bound of the true end; base cut no first press, so each Δ is a lower
  bound too.
* **The empty-queue floors** (*derived*): `python3 lab/exact-levers/floors.py 2148202 6574218 1878348` prints the new 0 ms row, during 2.02 s,
  38 400 B 1.98 s, paused 1.89 s, as the review derived. Against them (*measured*, wire medians) the base's 4.27 s is 2.1 times, the pause's
  2.00 s 1.06 times its own: as written.
* **M3 and M4 from the rows** (*measured*, medians by arm): step to press 22.3-27.3 ms on press 1 during (every link), 421-555 ms on press 2
  during on the links, 297-319 ms on loopback; press to ask 1.3-2.3 ms on press 1, 96.2-109.9 ms on press 2 during on the links, 121.8-140.0 ms
  on loopback (n1). **N1** (*measured*, `fillMs` paired by round and load, 20 each): warm tile +2 [-19, +40] (20 ms), +13 [-44, +47] (800 ms),
  +99 [-14, +172] on loopback, as written.
* **`summary.mjs`'s new bound, mutated** (10 mutants run here, 8 killed): the bound removed, `>` for `>=`, the wrong next press, the cut
  check dropped (every load bounded), the full count taken per arm, the *cut* flag dropped, `boundCut` not called, the next press's time for
  its step: each fails the test. Survivors: the round dropped from the load's key (m2), and `Math.max(viewDoneMs, bound)` (equivalent: the
  last frame seen always precedes the next jump).
* **B1's two readings for the pause and the 38 400 B start**: one rule, the same for both, side by side in the README, the status file and the
  plain words; EXACT-RACE-RUN's set follows the reading named. The warm decode placed outside the rule (its cost is CPU at the open, not bytes
  the exact frame took) is right.

**B1 (blocker): under reading A the 38 400 B start on the short queue is called ready with its view cost neither resolved nor bounded, while
the warm decode with a cost in the same state is "not shown free".** Reading A counts the view delay as a cost. On the 20 ms queue that delay
is **+145 [-185, +305], a lower bound** (one load cut): an interval reaching +305 ms that excludes nothing, read as a floor that the true value
sits above. The warm decode's fill cost on loopback, +98 [-14, +172], is in the same state and is judged "not resolved and not excluded ... so
not shown free". One evidentiary rule must hold for both: under reading A, **no lever is shown ready on either link**; the 38 400 B start on the
short queue is a gain with its cost not excluded (-708 ms [-916, -265] on the press, at least +145 [-185, +305] on the view), exactly as the warm
decode is. Where it matters: README §Verdict, reading A's first item and EXACT-RACE-RUN's set under reading A ("the 38 400 B start ... on the
short queue only"); the status file's verdict ("ready only on the short queue"); the plain words in both ("if it is a cost, only the wider start
is, and only on links with short queues") and the fix's owner question. Reading B is unaffected (a view delay is no cost there).

**m1: "9 of 50" is 8 of 50.** The fix's own breakdown (all three 5, the pause, the 38 400 B start and the tile 1 each, base none) sums to 8, and
`summary.mjs`'s *cut* column on `rows/18m-46-20-1204.jsonl` reads 0, 1, 5, 1, 1. Inherited from the review (its M1); in README §Results (the
cut loads) and the status file's verdict.

**m2: the bound's test has one round, so a load key without the round passes.** With `round` dropped from `load` in `boundCut`, every
round's load would take round 0's next jump; the test cannot see it. A second round in the test (a different next step) kills it.

**m3: three sentences left from the first reading.** `docs/lines/client.md` on `claude/exact-levers`, *Last verified*, still carries "the 38 400
B start ready" (EXACT-LEVERS's clause) beside the fix's; `docs/queue/EXACT-LEVERS.md`'s verdict ends with "The pause is a trade set by the
link's queue: decided by Amendment 12, it halves the press on a deep buffer and costs the view ~0.9 s on a shallow one", reading A's words
under reading B's authority; its plain words end "No owner decision asked here" while EXACT-LEVERS-FIX now asks one. Struck or corrected in
place, as the rest was.

**n1:** press to ask 109.9 ms (800 ms queue, 38 400 B) and 140.0 ms (loopback, 38 400 B) are quoted as "96-109" and "121-139"; "96-110" and
"121-140". **n2:** `summary.mjs` prints the link as its relay arguments (`--rate-kbit 18000 --delay-ms 23 --queue-ms 20`), the committed
summaries as "18 Mbit/s, 46 ms, 20 ms": every number is the script's, the label was edited after; a label map in the script, or a line in the
README, keeps a rerun's diff empty.

Commands (from `claude/exact-levers`'s root): `node lab/exact-levers/summary.mjs lab/exact-levers/rows/18m-46-20-1204.jsonl` (the *cut* column,
the bounds); `python3 lab/exact-levers/floors.py 2148202 6574218 1878348`; the mutants, one `replace` each in `summary.mjs` then `node --test
lab/exact-levers/summary.test.mjs`.

**In plain words, for the owner.** The fix did what was asked: the two changes that make the view wait for the lossless frame, pausing the view
and starting the lossless line wider, are now judged by one rule, with both readings in front of you, and every number it added comes out of the
test's own rows; the new code that counts the cut-short loads catches eight of ten deliberate breakages, the other two being one harmless and one
a gap in its test. One thing is still uneven. If a view that waits for the lossless frame counts as a cost, the write-up still calls the wider
start "ready" on the short-queue link, although there the view's extra wait is at least 0.15 s with an uncertainty from minus 0.2 to plus 0.3 s:
not shown to be free. The decoder warm-up, whose cost is just as uncertain, is called "not shown free". Treated alike, under that reading no
change is shown ready yet; under the other reading (the lossless frame first is simply the order you set) the pause and the wider start are both
ready, as written. Small slips besides: eight loads were cut short, not nine, and three sentences from the first write-up still say the old thing.
