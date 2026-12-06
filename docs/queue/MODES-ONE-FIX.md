state: done
started: 2026-12-06 02:16 UTC
heartbeat: 2026-12-06 02:19 UTC
by: v1g56EQn
outputs: claude/modes-one f9d5f9be6 (PR 497, draft, not merged): docs/design/modes.md corrected in place; docs/lines/client.md's entry
## Resume
Done 2026-12-06 02:19 UTC. Nothing to resume; MODES-ONE-FIX-REVIEW is due (blind), MODES-ONE-RUN waits for it.

## Result

Page text only, nothing built or run; *fixtures* none. Every change is in `docs/design/modes.md` at `f9d5f9be6`, its header naming the fix.

* **B1 closed** (§6.3 *A step's wait*): a step waits to its slice's first `shown` or, if the next step comes first, to that step, so a passed slice costs its whole 106 ms; the last step capped at 5 s. Worked case written: an arm passing every slice of R sums >= 3.8 s. §6.5: a reading cell is *better* only when the wait is better and slices passed is not worse; *worse* when either is worse.
* **B2 closed** (§6.5): times judged on the difference of medians in ms against max(30 ms, 5 % of P, |AA - P|), the ratio rule multiplied through by P, so a P median of 0 gives a 30 ms tolerance, not an infinite one (worked case: P 0, V 45 ms, *worse*). A call needs the median beyond the tolerance **and** its bootstrap interval clear of 0; else *unresolved*: re-run once with as many runs, still unresolved counts against the proposal. §6.6 says how `jump-summary.mjs` is extended (lab only).
* **B3 closed** (§6.5.1, option one): X enters the on-demand rule. F better on X is put down to the decided, unbuilt pause (Amendment 12, quoted; none in `client/` at `972b5fe3b`); the pause is queued as a row and X re-run on its tree; F still better there: the claim is wrong for the exact press and no removal is proposed. §2's claim kept whole; §3's X row and the owner screen say so.
* **m1** ~15 lines, the list in §1 (V:66, 185, 237, 442, C:24, 92, 123, 132, `view.js:34,54` added), checked by `git grep` at `972b5fe3b`. **m2/m3** §7 and the owner screen against `main:lab/window-v0/jump-1202-summary.txt`: F CLEAN J1 x0.92 and V CLEAN J3 x0.93 BETTER named, V CLEAN J1 x0.89 BETTER added, the scroll x1.13-1.19 CLEAN and LTE, x1.09 LOSS back, LOSS forward x0.92, J3 CLEAN x1.09. **m4** §3: LTE link-bound at 13.5 slices/s (decode 22), no wait at 9.4; LOSS's goodput 3-5 Mbit/s (0.8-1.3 slices/s) makes both arms link-bound: on demand ~0.9-1.4 s against ~0.74-1.24 s a slice, x1.1-1.25 (derived); §6.4's R/T/B row moved to match (LOSS a tie or F slightly worse). **m5** T turns mid-series: R runs 0 to 37, T back 15 to 22; held behind 37: 7 at -g1, 5 at -g8 (derived from `wantFrom`/`nearestGroups`). **m6** H's hand port, ~8 lines, its commit named. **m7** hours: ~880 visits, 4-6 h, rows pushed per cell.

**For the owner, in plain words.** The test plan for "one mode" had three holes, now closed before anything runs. A slice you scroll past without it appearing now counts as a full wait, so a mode cannot look fast by skipping slices. Where today's viewer never waits, a difference of more than 30 ms now counts as slower, instead of every result being called a tie. And the lossless button, the one place where "on demand" can win today, is part of the decision: if it wins there, the pause you already decided on (the background download stops while a lossless slice is on its way) is built first and the button measured again, before any removal is proposed. One correction of substance: on the lossy link both modes are starved by the link, so the theory now expects only a small difference there (about 10 to 25 %), not two to four times; the clear difference is expected on the LTE link.
