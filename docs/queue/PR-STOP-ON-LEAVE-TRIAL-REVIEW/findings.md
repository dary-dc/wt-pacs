# PR-STOP-ON-LEAVE-TRIAL-REVIEW: findings (2026-12-23, blind)

Reviewed: PR 780, `claude/pr-stop-on-leave` at `ca1304563` (into `claude/one-downloader-trial`), against its brief, §Reviews
and the trial's own pre-registered page `docs/client/evidence/exact-stream-stopped-on-leaving.md` at `9894f4fbd`.

## The measurement: holds

* **Pushed before the count** (read, git): the page `9894f4fbd` at 19:43:54 UTC, the pilot `9322a92ca` 19:56:51; the first
  counted row `t` 19:57:05.8, the last 21:13:18.5, timestamps monotone. The pre-registered sections are unchanged from
  `9894f4fbd` to the tip (diff read: only the opening line's row name, the pilot and the results added); `rule.py`,
  `run.mjs` and `client/` unchanged from `4b85aa7df`/`b16e8beb5` to the tip.
* **Rows are what the page says** (`recheck.py`, own code, not `rule.py`): 576 rows, 0 errors, 8 void (PR LOSS 3, PRS LOSS 2,
  REL LOSS 1, PR DEEP18 1, PRS DEEP18 1 = REL 1, PR 4, PRS 3; LOSS 6, DEEP18 2, as the page). Rounds 12 DEEP18, 12 LTE, 24
  CLEAN, 48 LOSS. Every (form, round, cell) triple runs REL, PR, PRS once, in all six orders, 32 times each: balanced.
* **Recomputed** (own bootstrap, another seed): every Δ, interval, n and margin of the results table within a few ms of the
  page's (LOSS press [−22, +15] against [−22, +10]); every verdict the same. Against REL: J1 DEEP18 −264/−165, LOSS −455/−134,
  press DEEP18 −667, LOSS −1 426; the refill end −0.23 to −1.02 s: as the page. A stop in all 94 PRS XJ visits, none in REL's
  or PR's.
* **Arms at their best** (read, `run.mjs` diff): PRS is PR's `{ pause: "stop", cwnd: false }` plus `stopOnLeave`; `REFILL_XJ`
  and the refill end's port change apply to every arm alike.
* **Inside its fixtures**: the verdict is scoped to the container, the relay, `dbts_b1`; no phone or reader's wait claimed.

## The code

Tests rerun at the tip: downloader, consumer, controller (81/81), the TS session's `test/run.mjs`, `build.sh` to its pin,
`tsc` type-check, comment budget: all pass. `scripts/gate.sh --quick` stops at its prerequisites here as in the trial (the
WASM client missing, no `wasm-pack`; log beside this file). **CI**: no check run exists on `ca1304563` (the gate runs on
`claude/release-*` pushes only), so "PR 780's CI is the check" has nothing to read.

Mutants redone (`mutants.py`, 18): 15 killed, 3 survive (M1, m1).

### B1 (blocker): a pressed slice is not asked again when the reader returns to it while the slice they leave is being re-asked

`controller.js` `show()` cancels the left slice's ask, then calls `#askExactAhead()` at once; the cancel's rejection reaches
`#fetchExact`'s catch, and so `#left`, only in a later microtask. While it is pending, `#fetching` still holds the left slice,
so when that slice is `#askedAhead` (it was itself re-asked on a return) `#askExactAhead` returns early, and `#left` asks
nothing after clearing it. **Shown** by `probe-test.mjs.txt` inserted into `client/view/controller.test.mjs` at `ca1304563`:
press 1, go to 2, press 2, back to 1 (1 re-asked: asks `[1, 2, 1]`), back to 2: asks stay `[1, 2, 1]`, slice 2 shown,
pressed and never asked again until the reader moves. *Not in the counted rows* (one press, one jump to an unpressed
slice; read), so the measurement stands; it is the code proposed to the owner that breaks.
Simplest fix (theory): `#left` ends with `this.#askExactAhead()`; its `#askedAhead` reset can then go (m2).

### M1 (major, test gap): the "never while only near" claim has no test that kills its mutant

Removing `this.stopOnLeave ? undefined :` from `#askExactAhead` survives the whole controller file: the test's only later
move is back to slice 1. The page's table says "re-asked while near ... fails". With B1's fix this guard is what keeps a
left slice from being re-asked at once, so it needs its test (a move from 2 to 3 must not re-ask 1).

### m1 (minor, test gap): consumer `cancel` keeping its waiter survives

Removing `this.#waiters.delete(index)` from `DownloaderClient.cancel` passes `consumer.test.mjs`; the effect is a later
`requestFrame` of the same index refused as "already requested". A return to the slice asks it again, so it needs one assert.

### m2 (minor, simpler form): `#left`'s `#askedAhead` reset does nothing

Removing it survives; with `#fetching` cleared, `#askExactAhead`'s guard is already false.

### m3 (minor, wording): LOSS's bytes for nothing are put against DEEP18's 2.16 MB

The page says 254 kB is "0.12× of the 2.16 MB PR's exact session sends whole" for DEEP18 and LOSS; on LOSS PR's exact
session sends a median 3 068 698 B (retransmits), so 0.08× of it (0.12× of the 2 113 277 B frame). `rule.py` prints it.
Also `stop_sending_rx` on LOSS is 2 in 26 and 1 in 21 visits, not 2.

### m4 (minor, wording): XJ's link bytes stand in MB alone

The results table quotes XJ's link-byte savings in MB only (the file's rule: bytes as sent for each byte needed, a saving in
MB may follow). Recomputed against the page's own denominator (9 670 087 B): XJ REL/PR/PRS DEEP18 1.48×/1.06×/0.87×, LTE
1.53×/1.53×/1.32×, CLEAN 1.48×/1.48×/1.37×, LOSS 2.58×/1.37×/0.91× (the denominator includes the whole exact frame the XJ
reader leaves, so under 1.0× is possible: a per-cell "needed" would be honest).

### n1: the count of lines

`git diff -U0 2f051f131 b16e8beb5`, non-test, non-comment, non-blank source: +33 −3, not +30 −3 (the page's own method may
leave out closing braces; not stated).

## Verdict

One blocker (B1) and one major (M1), both in the code PRS proposes, not in the measurement. Fix rows appended:
PR-STOP-ON-LEAVE-TRIAL-FIX and its review. Not ready to merge.
