# NEARBY-STRIP-AGAINST-DESIGN-FIX-REVIEW: findings

Blind review, 2026-12-24, of `claude/nearby-strip-design` `abd422761` (PR 799, draft, into `claude/release-v0`) against
`docs/queue/NEARBY-STRIP-AGAINST-DESIGN-REVIEW/findings.md` (B1, M1, m1), the fix row's brief and §Reviews of
`docs/queue-measure-2026-12-22.md`. Fixtures: node 22.24 on a cloud container, the branch's stand-in
(`client/view/window.test.mjs`: the real controller, store and downloader; stand-in transport and decoders; no cache, no link,
no paint). Nothing in a browser or on a phone; every count below is *derived* from that stand-in.

## Rerun

* `client/view/window.test.mjs`, `client/view/controller.test.mjs` (82/82), `client/view/presets.test.mjs`,
  `client/transport/downloader.test.mjs`: pass at `abd422761`, and on a scratch `--no-ff` merge of it onto
  `origin/claude/release-v0` (clean, no conflict).
* `WINDOW_ROWS=1` at `abd422761` reproduces `docs/client/evidence/raw/nearby-window/window-in-frames.jsonl` byte for byte
  (9 588 rows). Against `dad9fa091`'s rows: `held` and `strip` identical at all 9 588; only `promised` (2 254 rows) and
  `kinds` (1 153) differ. Every row with a kind is `split`, at g 8, reading down: 1 153.
* Comment budget ok; `scripts/check_links.py`: the release's same 3 unresolved; line docs within 12 288 bytes on the scratch
  merge (`docs/lines/client.md` 12 285).
* Not run: the full gate (the WASM client prerequisite, as the fix row's own log says); no CI check ran on `abd422761`.

## B1: closed

* `promised`, `mismatch` and `heldAt` in `window.test.mjs` are byte-identical to `30a0ae86c`'s: no `least` branch, 3:1 at
  every group length. The rest of the file's diff from `30a0ae86c` is the pass test (m3, disclosed), the `strip` field and the
  final assertions.
* The final assertions exempt only `g 8 split`, assert its count (1 153) and that every one reads down.
* Mutants redone in `windowOf` (the promise test alone): rounding reading up too, 2 857 split places, the count fails; with
  the count set to 2 857, *design is reading down only* fails; no rounding, 0 places, the count fails; reading up only
  (`toward > 0`) and no rounding also fail the pass test. In the test: a 2:1 promise gives `g 1 split: 2110 places`, the fault
  list fails. The fix row's figures match.
* `nearby-window.md` §1 and §2 corrected in place with dated *Corrected* notes, the first wording quoted; §2 and *In plain
  words* name the downward split a design choice for the owner. `docs/client/design.md`'s Decided line scopes the measured
  tie to the window counted in groups and says reading down in groups is not 3:1 (m2). No other "every place matches" or
  relaxed-promise wording left in `docs/` or `client/`.

## M1: closed

Built independently, two compute-on-every-landing variants of the fixed controller's `#filling()`: (A) `this.want()` on every
call; (B) the order recomputed from `#parts()`, nothing set. Each passes *a scripted session's wants and progress are unchanged*
at g 1 and g 4 against the committed `SESSION_WANTS` / `SESSION_PROGRESS` (unchanged by the fix) and fails only *frames landing
compute no want order*. A stale-fill mutant (`#fill ??=` in `want()`) fails the session test; a one-frame change to
`SESSION_WANTS[4]` fails it at g 4. The comment states the reference's origin.

## m1: closed as the brief words it

`toward <= 0` → `toward < 0`; the rows' `held` and `strip` are identical, and the mutant back to `<= 0` passes every test, as
the review found: the clause was dead. Behaviour unchanged beyond it.

## Nothing else changed

`dad9fa091..abd422761` touches `controller.js` (m1 and its comment), `controller.test.mjs` (one comment), `window.test.mjs`,
`design.md` (the one line), `nearby-window.md`, the raw rows (re-recorded), `docs/lines/client.md` (one row, one trimmed word).
All inside the fix brief.

## Minor (no fix row)

* n1. The g 4 reference is derived from the fixed controller's own window (`#parts()`), so the session test checks that
  computing on a want equals computing on every landing, not the window itself; the window is `window.test.mjs`'s. The
  comment says so ("a variant of this one"); true as written.
* n2. `docs/lines/client.md`'s 12-24 row says "review owed"; it is 12 285 bytes, 3 under the limit, so its update at the
  merge needs a trim. Not pushed here: a review pushes nothing to the branch it reviews.

## Verdict

No blocker. Ready to merge: claude/nearby-strip-design, abd422761.

## In plain words, for the owner

The fix does what the review asked. The test now checks the window against the rule as first written, three ahead for one
behind everywhere, and names the one place it differs, reading downward through grouped frames, as a counted design choice;
if that count moves, the test fails. The page and the design line now say so plainly instead of "everything matches". The
older session test is checked again against a version of the controller that recomputes on every frame, and it agrees. What
the viewer holds did not change. Your decision stays open: keep the downward split (fewer decodes) or ask for 3:1 there too.
