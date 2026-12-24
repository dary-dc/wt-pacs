# NEARBY-STRIP-AGAINST-DESIGN-REVIEW: findings

Blind review, 2026-12-24, of `claude/nearby-strip-design` `dad9fa091` (draft PR 799 into `claude/release-v0`, base `8d8f81d40`),
against the brief in `docs/queue-measure-2026-12-22.md` and §Reviews. Fixtures: node 22 on a cloud container, the branch's own
stand-in (`client/view/window.test.mjs`: the real controller, store and downloader, stand-in transport and decoders, no cache, no
link, no paint); nothing on a browser or a phone.

## Rerun

* `window.test.mjs`, `controller.test.mjs` (82/82), `presets.test.mjs`, `downloader.test.mjs`: all pass at `dad9fa091`.
* The branch's `window.test.mjs` on the release `8d8f81d40`: fails with exactly the page's counts (g 8: over 1 224, split 1 582,
  short 394, strays 48 places).
* `WINDOW_ROWS=1` at `dad9fa091` reproduces `raw/nearby-window/window-in-frames.jsonl` byte for byte (9 588 rows).
* Mutants redone (each against the four test files): no keyframe rounding, never the next group's keyframe, rounded after a
  one-step turn, the want decoded to the group's end, the fill to the group's end: all killed by `window.test.mjs`.
  `toward <= 0` → `toward < 0` in `windowOf` (no rounding when still): **survives** (m1).
* Comment budget ok; links: the same 3 unresolved as the release; line docs within 12 288 bytes. The full gate not run here
  (the WASM client prerequisite, as the row's own log says); no CI ran on the branch.

## Blocker

**B1. The promise was relaxed after the fix, and the page reports "every place matches" against the relaxed one.**
The promise written first (`30a0ae86c`, `promised(c, n, w, dir)`) asks ⌊(W + 1)/4⌋ behind and the rest ahead once the direction
is set, at every group length. In `5ea05ea0b`/`d4557522d`, with the fix, `promised` gained
`if (dir < 0 && g > 1) return { ahead: c > 0 ? 1 : 0, …, least: true }`: reading down in groups only "one frame ahead" is promised.
`30a0ae86c`'s test run against `dad9fa091` (its pass assertion disabled so the promise test runs): **g 8 split: 1 153 places,
first W 4 at 47↓** (*derived*, this review). So the brief's (c), "never the 3 ahead for 1 behind that the design promises", is
fixed reading up and not reading down (at W 15, 7 to 14 ahead, the page's own §2), yet §1 says the promise was "written first"
and §2 "every place matches at g 1 and g 8". The page does describe the downward split and asks the owner about it; what is wrong
is the verdict's form: a mismatch with the promise turned into a promise. Fix: keep `30a0ae86c`'s promise in the test, name the
downward split **design** in an expected list with its count (as the release's table names its own), correct §1 and §2 in place
(`docs/adr/disk-access.md` §2's model), and the `design.md` line that says "in frames at every group length".

## Major

**M1. The scripted-session test's g 4 expectation is re-recorded from the fix itself.** `controller.test.mjs`
`SESSION_WANTS[4]` / `SESSION_PROGRESS[4]` were "what `wantSession` gave on the controller that computed the order on every frame
landed (55da266aa)": a reference from another implementation. They are now the fix's own output, so at g 4 the test claims
"unchanged" against itself and checks nothing (the companion test, *frames landing compute no want order*, still holds the rule).
Fix with B1: either re-derive the g 4 expectation from a compute-on-every-landing variant of the new controller, or restate the
claim as recorded at `dad9fa091` and say its reference is gone.

## Minor (no fix row of their own)

* m1. `windowOf`'s "or no side is" (`toward <= 0`): with `toward < 0` the 9 588 places are identical and every test passes. Test it,
  or drop it for the simpler `toward < 0` and the page's "or no side is".
* m2. `docs/client/design.md`'s Decided line still says "three ahead of the reader for each one behind … the held groups first
  after a one-step turn", and its *measured* tie at G 8 was measured on the window counted in groups; the appended clause should say
  the measurement's scope is the old window and that reading down in groups is not 3:1.
* m3. The pass test was weakened from "each frame on the wire once" to "fewer than g again" (`window.test.mjs`): disclosed on the page
  as the one cost. With the device's cache a second fetch is a decode, not the link (*theory*, the brief's own words); not measured.

## Simpler form looked for

`wantOrder` losing its group branch and `decodedCount`'s floor of two groups going are simpler than the release. `windowOf`'s two
keyframe branches (own group from the frames above, else the next group's) are the most intricate new code; each is killed by a
mutant, so neither is dead, but m1's clause is. Nothing outside the brief changed (the line doc's two shortened PR rows are the size
rule). (b) is handed to NEARBY-PLAY-TIME with its review, as the brief allows.

## Verdict

Not ready to merge: B1 and M1 go to NEARBY-STRIP-AGAINST-DESIGN-FIX on `claude/nearby-strip-design` and its review. The code's fix for
(a), the over-window floor and (c) reading up stands on the rerun.

## In plain words, for the owner

The change makes *nearby* hold exactly as many frames as its memory allows, with no stray frames at the series' end, and three ahead
for one behind when you read upward; the tests and rows behind that rerun and hold. Reading downward through grouped frames it still
does not keep three ahead for one behind (it swings between 7 and 14 ahead of 15), and the test that was written to catch exactly this
was loosened afterwards so that it passes; the page then says everything matches. That needs saying plainly, as a design choice you
decide, before this merges. One older test also now checks the new code against its own output.
