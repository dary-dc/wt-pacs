# LIST-LOSSES-TRACED-FIX-REVIEW: findings

Blind review, 2026-12-30, of `claude/list-losses-traced` `b2dc42c54` (PR 1098, draft into `claude/list-under-cubic`) against
`bf0ae817b` (the reviewed tip), its ledger copy `docs/queue/LIST-LOSSES-TRACED/page.md` (ledger `0d4e03822`) and LIST-LOSSES-TRACED's
Result, by a session that wrote none of the work, its review or its fix; against `docs/queue/LIST-LOSSES-TRACED-REVIEW/findings.md`
and `docs/queue-measure-2026-12-22.md` §Reviews.

**Verdict: holds.** B1 and m1–m4 are closed by the findings' words; every added number recomputes; nothing else changed. Two minors below.

## What changed (`git diff bf0ae817b b2dc42c54`)

`docs/design/evidence/list-losses-traced.md` (§1 table, §4, §5, §6, the owner's prose) and `docs/lines/transport.md` (the line's entry).
No code, model or row file changed. The ledger copy equals the branch file at `b2dc42c54` but for its header comment and the
"Proposed lines" appendix, which the fix did not change.

## Each finding, and each added number recomputed (in this container, Python 3)

* **B1, closed.** §4 gains SMALL's three rows; each equals `lab/want-message/model/arms.txt` (and `arms.jsonl`): r40 139, 136, 262,
  147, 136, 136, 162; r150 236, 232, 444, 233, 232, 232, 264; c725 625 in every arm. `bytesPerByteNeeded` is 1 in all 21 SMALL
  arms of `arms.jsonl`, and `check.txt` holds no SMALL line, as §4 says. The rows' medians beside them, by
  `python3 lab/want-message/under_cubic.py lab/want-message/rows/fixed-tip-small.jsonl` (rows unchanged since `b16e123c4`):
  r40 T 1 160 (126–1 174), L 126; r150 T 588, L 587; c725 T 240, L 240; bytes per byte needed r40 1.078 / 1.001, r150
  1.074 / 1.000, c725 1.000 / 1.072: all as quoted. §5's two "never slower" / "none lost" claims, §6, the owner's prose and
  LIST-LOSSES-TRACED's Result are scoped to the six gesture cells, and the SMALL wins are said **not shown** under S. The second
  change after the predictions is named in §4 and is what `9ed444c56` did to `run.mjs` (`c.small ? r.waits[0]?.wait`), which
  matches `under_cubic.py` `measure` (`steps[0]` for SMALL).
* **m1, closed.** BURST c725 stop 30 (`python3 lab/want-message/losses.py` over both row files): L 870, 862, 887, 861, 867 ms
  over 5 kept visits, median 867, frames 27, 28, 31 ahead (31 past the stop); T 644, 640, 640, 643, 640, 641, median 640.5,
  frames 27, 28, 29.
* **m2, closed.** r40 SMALL L: telemetry arrivals 601 frames (30 050 000 B) for 600 in rounds 1, 2, 7, 8, 9, 10 (6 of 12), 1.002 each.
* **m3, closed.** §1 now "set by rate × refill time (§4); the model takes 64 kB" (S's most unsent at a write 63 700 B in `arms.jsonl`).
* **m4, closed.** "at a fitted 8 MB send window" leads the c725 clause in §5, the owner's prose and the Result.

## Minors (no fix row for them alone, §Rules of this file; for the row that gathers minors)

* **m1. The line doc is over the gate's size.** `docs/lines/transport.md` is 12 332 bytes at `b2dc42c54` (12 224 at
  `bf0ae817b`, 12 287 on `claude/list-under-cubic`): the gate's "every line doc … at most 12 288 bytes" step fails on the branch,
  which is its merge onto its target (the target is an ancestor). Its "Owed: the fix's review, then the owner" is also now
  "the owner". Not edited here: the review does not write on the reviewed branch.
* **m2. Wording.** The owner's prose says the simulation "reproduces today's behaviour on every gesture test"; §2 says 17 of 18
  cells (r40 NORMAL's 16 lands after the model's visit ends). "almost every" or "17 of the 18" would match.

Not run: `scripts/gate.sh` (docs only; the WASM client's build the gate needs is missing here, as the fix's gate log says);
the comment budget passes; CI has no run on `b2dc42c54` (PR 1098 is not into `claude/release-v0`).

Fixtures and limits (the page's §6, unchanged): `dbts_b1`'s 50 frames padded to 2.08–2.20 MB and 600 frames of 50 000 B, three
simulated links (r40, r150, c725), `cubic-restart` not the deployed `bbr-bound`, no loss, no phone; the model one visit a
cell, its send window fitted. Nothing was rerun beyond the scripts that read the saved rows and model output.

## For the owner, in plain words

The fix does what the review asked and no more. The page now shows the simulation's result on the many-small-images test,
says plainly that the simulation does not reproduce today's behaviour there, and limits "the design is never slower than
today" to the six gesture tests it did reproduce. Every number added was checked against the saved data and matches. Two
small leftovers do not change any conclusion: the transport line's notes file is now 44 bytes over the size the checks allow,
and one sentence says the simulation matched "every" gesture test where it matched 17 of 18.
