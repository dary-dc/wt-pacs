# LIST-LOSSES-TRACED-REVIEW: findings

Blind review, 2026-12-30, of `claude/list-losses-traced` `bf0ae817b` (PR 1098) and its copy `docs/queue/LIST-LOSSES-TRACED/page.md`,
by a session that wrote none of it, against the brief (`docs/queue-list-2026-12-30.md`) and `docs/queue-measure-2026-12-22.md` §Reviews.

## Rerun (in this container, Node 22.24, Python 3)

* `python3 lab/want-message/losses.py` over both row files at `b16e123c4` (unchanged on the branch): VOID counts, §1's stops and frames ahead as the page quotes them.
* `node lab/want-message/model/run.mjs` → byte-identical to `arms.jsonl`; `ARMS=T,L … | compare.py` → byte-identical to `check.txt`; `arms.py arms.jsonl` → identical to `arms.txt`. The model has no randomness, so this proves the files are the code's output, not that the model is right.
* Recomputed from the rows: TURN-CLOCK L 1 608.5 / 1 302 ms against T 4 / 4; BURST's third stop L 9 382.5 / 9 493 (ranges 9 382–9 386, 9 492–9 496) against T 485.5 / 596; FLICK c725 934 / 762; JUMPS c725 918, 943 against 762, 763. All as quoted.
* Order: predictions (§3) in `4fbd0df71`, arms in `9ed444c56`, after; §3's text is unchanged between them. Spec §4 read against the model's `SPEC` arm: fifo rank, no write for a message, whole frames begun only under L, one bit cleared by `again`. The arm is the spec as written.

## Blocker

**B1. The verdict that the spec loses nothing to today is wider than what was shown: SMALL was run and left out.** `run.mjs` runs SMALL on every link and arm; `arms.txt` gives the model's stop (ms): r40 T 139, L 136, L+fifo 262, S 162; r150 T 236, L 232, L+fifo 444, S 264. S is over T and L on both, and L+fifo near twice. Neither is in §4's table or §5, and §5 and the owner's prose say, unscoped, "No stop under S is slower than today's" and "The gestures the list won: none lost under S against today". The model's SMALL is not today's either (the rows: r40 T 1 160, L 126; r150 T 588, L 587; `check.txt` holds no SMALL line), so these numbers show nothing about readers — but SMALL is where the list won most (r40 126 against 1 160 ms; bytes sent per byte needed 1.000–1.001 against 1.074–1.078 at r40 and r150, `under_cubic.py`), which the brief's step (3) asks to be run and any rule that loses it named. *Fix:* report SMALL in §4 with the model's mismatch to the rows; scope §5's and the owner's "never slower than today" to the six gesture cells; say that the list's SMALL wins (time at r40, bytes at r40 and r150) are not shown under S, or show them. The same commit names the second change made after the predictions (`run.mjs`: SMALL's stop from the last step to the first, as `under_cubic.py` `measure` has it), which §4 does not.

## Minors (no fix row for them alone; the fix row takes them)

* **m1.** BURST c725, §1: the sixth stop (frame 30) is also a loss, L 867 against T 640.5 ms (medians), with 31 — past the stop — among the frames ahead (`losses.py`). §1's row quotes stops 20 and 25 only.
* **m2.** bytes twice: L at r40 SMALL arrives 601 frames for 600 in 6 of 12 visits (1.002); §1 names c725 only. Within the old page's tie, but it is a frame twice.
* **m3.** §1's table says the spec's limit is "a few tens of kB"; the spec (§4) sets L by rate × refill time and the model takes 64 kB: name the model's value where it is used.
* **m4.** The c725 loss that remains rests on the fitted send window alone (tie at 6 MB, one frame at 8, two at 10, §4): the page says so; the Result's "remains under the spec" should carry the same "at a fitted 8 MB" in its first clause.

## Holds

§1's causes for TURN-CLOCK and BURST at r40/r150 (rank and message), FLICK and JUMPS at c725 (the send window), predictions 1–5 as scored, the corrections to `LIST-DESIGN` §7, the VOID list, the scope (§6). The case-by-rule table (§5) holds for the six gesture cells.

## For the owner, in plain words

The tracing of where the built list lost is right and reproduces exactly from the saved rows and the simulation. One claim goes too far: the page says the written design is never slower than today, but the simulation was also run on the many-small-images test, where it does not reproduce today's behaviour and where the design came out slower than both today and the build; that test was left out of the page. Since that test is where the list helped most (much faster at the jump on one slow link, and no image sent twice), the page has to say that this win is not yet shown to survive the design. A short fix row does that; nothing needs to be rerun.
