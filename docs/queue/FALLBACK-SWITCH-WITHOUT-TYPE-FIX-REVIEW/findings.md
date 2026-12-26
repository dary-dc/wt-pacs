# FALLBACK-SWITCH-WITHOUT-TYPE-FIX-REVIEW: findings (2026-12-26)

Blind: this session wrote none of the fix. Reviewed `claude/fallback-switch-without-type` at `f8dee678c` (PR 924, draft
into `claude/release-v0`): the fix `8709f5cd2`, its line doc `67886b643`, the release merge `f8dee678c`. Fixture: a 4-core
cloud container, Node 22.24.0, the default 10 s `decodeMs`; behaviour only, no time quoted beyond this host. Harness written
here, not the fixer's: `wait11.sh` (an 11 s wait before the suite's exit, a count of 10 000 ms timeouts that ran),
`mutants.sh`, `mut.py`; rows `wait11.txt`, `ten-runs.txt`, `mutants.txt`.

## Claims rerun (measured)

* **11 s wait, before and after.** `claude/release-v0` `2c2fc1849`, `f238db911` and PR 924 before the fix `6ed4935fe`:
  19 failed, 33 decode deadlines fired, each. The fix `8709f5cd2` and the head `f8dee678c`: 0 failed, 0 fired. The fixer's
  19 and 33 reproduce.
* **Ten runs.** `f8dee678c`'s suite, plain, 10 in a row: 10 green, 0 FAIL, 12.2–12.5 s each (this host only).
* **Mutants redone.** Each of the 23 `await answerAll(` lines (25 worlds: two lines loop over worlds) removed in turn, under
  the 11 s wait: 23 of 23 fire a deadline (1–3 each); 4 also fail the suite's guard (1, 2, 5, 11 checks: the 19). The
  fixer's 22 of 22 and its 4 reproduce; the counts differ only by how the loop lines are counted.
* **The three tests moved to `keepingDecoders()`** (`aHeadThatCrossesTwiceIsDecodedOnce`, `theLabsStampsRideTheTelemetry`,
  `aFrameAskedDuringAFillIsDecodedOnce`), which the fixer did not mutate against `downloader.js`: a mutant posting each
  decode twice, enabled only while those three run, fails all three (`not 2 times`, `4 dispatched`). Their checks read the
  stand-ins' held decodes; nothing finishes before the checks, so held equals dispatched. Each `answerAll` runs after its
  test's checks: no claim changed.

## Nothing outside the brief

`8709f5cd2` touches `client/transport/downloader.test.mjs` only; `67886b643` the line doc only. The release merge,
redone here, conflicts only on the suite's closing `console.log` line; `f8dee678c` resolves it (both phrases kept) and
differs from the automatic merge in that line only. `downloader.js` unchanged by the fix. CI on `f8dee678c`: gate (product),
gate (lab), parts, deploy, gate-passed success. Comment budget ok on the head.

## Simpler form

Plan option (1), the simplest, taken: one three-line helper and a `terminated` flag on the stand-in; option (2)'s extra
number avoided. No simpler form found.

## Minors (for the minors' row; none blocks)

* **m6** (the fixer's m5, confirmed): 19 of the 23 mutants pass the suite, plain or waited: the guard counts only a frame
  failed to the page, so a leak that only replaces a decoder is invisible to it. Counting any decode deadline that fires
  (the stand-in's `terminate` or the `replace` reason) would make every repair self-checking.
* **m7** (scope): plain, PR 924 before the fix (`6ed4935fe`) ran 3 of 3 green here; B1's 5 of 6 red is from its own host. The
  11 s wait is what shows the leak on this one.

Ready to merge: `claude/fallback-switch-without-type`, `f8dee678c`.

## In plain words

The fix makes each downloader test answer the stand-in decoders it left waiting, so no ten-second timer from one test
can fire later and fail the suite on a slow machine. Rerun here, the old suite trips 19 checks if it is held open 11
seconds; the fixed one trips none, ten plain runs were green, and taking back any one repair makes a timer fire again.
Only the test file changed. One weakness stays: the suite's own guard would not notice most of these leaks coming back.
