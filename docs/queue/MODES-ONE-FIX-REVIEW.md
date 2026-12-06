state: done
started: 2026-12-06 02:41 UTC
heartbeat: 2026-12-06 02:43 UTC
by: 92Xiz15n
outputs: findings here and in PR 497's body. claude/modes-one at f9d5f9be6 read, nothing pushed to it, not merged
## Resume
Done 2026-12-06 02:43 UTC. Nothing to resume; no blocker open, so MODES-ONE-RUN's need ("MODES-ONE done and reviewed") is met.

## Result

Blind review of `docs/design/modes.md` at `claude/modes-one` `f9d5f9be6` (PR 497) against `docs/queue/MODES-ONE-REVIEW.md`.
Read and derived only; nothing run; *fixtures* none. **No blocker open; four new minors, none moving a call.**

**B1 closed** (§6.3). Worked case, an arm that passes every slice of R: 37 steps (slice 0 is the first picture), 36 passed
at 106 ms each = 3 816 ms plus the last, capped at 5 s, so >= 3.8 s (*derived*), against ~0 for an arm that shows on time.
A late `shown` costs under 106 ms, a passed slice exactly 106 ms: showing never scores worse than passing. The joint call
(§6.5, worse when either measure is worse) closes the rest.

**B2 closed** (§6.5). Worked case, P's median 0: tolerance max(30, 0, |AA - P|) >= 30 ms, finite; V at 45 ms is beyond it.
The brief's "say whether a call needs its interval clear of the tolerance" is answered as *clear of 0*, plus the median
beyond the tolerance; *unresolved* re-run once, then counted against the proposal, which fails safe both ways (an
unresolved F-better goes to the re-check, an unresolved V-worse keeps R3 off). §6.6 extends `jump-summary.mjs` to match.

**B3 closed** (§6.5.1, the brief's first option). Worked case, F better on X: the pause (Amendment 12) is queued as a row,
X re-run with 15/15/9 runs; F still better, removal not proposed. §2's claim kept whole; §3's X row and §6.4 agree. X's
press at first picture + 1 s falls inside P's fill on LTE and LOSS (16 slices of 0.464 MB = 7.4 MB, ~1.2 s at 6.25 MB/s,
*derived*), so the cell tests what it claims there; on CLEAN the fill may be over.

**Minors closed.** m1: `fillMode` at C:24-25, 92, 123, 132, 133, 161, 308; V:50, 66, 185, 212, 237, 320, 399, 442;
`client/view/view.js:34,54`, read at `972b5fe3b`. m3: §7's scroll row and V CLEAN J1 x0.89, and the owner screen's
x1.09-1.19, match `main:lab/window-v0/jump-1202-summary.txt`. m4: 0.464/6.25 = 74 ms, 38+74+134 = 246 ms, x2.4; LOSS
0.464 MB at 3-5 Mbit/s = 0.74-1.24 s, on demand 0.91-1.41 s, x1.14-1.24 (*derived*, matches x1.1-1.25). m5: at slice 37,
`wantFrom` (g1, w 15) holds 30-36 behind, 7; `nearestGroups` (g8, w 15, two groups, toward +1) holds 32-47, 5 behind
(*derived*, read in code). m6: §6.1's H row. m7: R+T 2x39x4 = 312, B 156, C 2x39x3 + 18 = 252, X 156: 876 (*derived*).
**No new cell a far jump**: R and T one slice a step, B contiguous from 0, X on the shown slice.

**New minors (optional, for the run session to read).**
* n1, m2 half-done: §3's *open* row still reads "measured x0.98-1.05, all three"; the summary's first-picture rows give
  F x0.92-1.01 and V x0.93-1.04 (§7 has them). One phrase.
* n2: "its slice's first `shown`" should read *the first `shown` of that slice after the step*: `shown` fires on every
  paint (C:222), and T revisits slices R already showed.
* n3: §6.5.1's H re-check runs 9 a side on every form, where the cell had 15 on LTE and LOSS; "H not worse than F" on
  fewer runs leans toward the claim. 15/15/9 as X's re-check uses.
* n4: §3 says the pause removes R3 from X "but not the bytes already written" (O4's case). If F still wins X with the
  pause, that is a second known cause, and §6.5.1 calls the claim wrong for the exact press without naming it. It fails
  safe (no removal); the page could name O4 as what the re-run would then point at.

**For the owner, in plain words.** The test plan for "one mode" had three holes; all three are closed, and I checked each
with a worked example. A mode that skips the slices you scroll past now pays for each one, so it cannot look fast by
skipping. Where today's viewer never waits, 45 ms slower now counts as slower instead of being called a tie. And the
lossless button is part of the decision: if on demand wins it, the pause you already decided on is built and the press
measured again before anything is removed. What is left is wording: one number in §3 still shows the old range, and two
places could be stricter (the re-check's run count, and naming the second known reason the lossless press could lose).
None of it changes what the run would decide, so the run can start.
