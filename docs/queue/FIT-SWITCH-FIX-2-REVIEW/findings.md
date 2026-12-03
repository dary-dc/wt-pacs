# FIT-SWITCH-FIX-2-REVIEW: PR 474 at claude/fit-switch 761565c8a

Blind re-review (this session wrote none of FIT-SWITCH, its fixes or their reviews), against FIX-REVIEW's B1 and
FIX-2's brief.

## B1: closed

* **The three cases pass** (*measured*, node 22.23.5): `FIT-SWITCH-FIX-REVIEW/race.test.mjs` copied into
  `client/view/` at 761565c8a, 3/3 pass (all three failed at 18b9189f2, FIX-REVIEW). The same three, plus a step case,
  are now in `controller.test.mjs`: 58/58 pass.
* **Their mutants fail** (*measured*, `mutants.py` here, run from the tree's root with the race file copied in):

  | mutant of `controller.js` | controller.test.mjs | race.test.mjs |
  | --- | --- | --- |
  | M1 the skip line removed (a late level picture put) | 3 fail | 2 fail |
  | M2 no drop before the put | 2 fail | 1 fails |
  | M3 the skipped picture not counted | 1 fails | passes (it checks no count) |
  | M4 a step waits on its level picture only | 1 fails | passes |
  | M5 the drop moved after the put (the old order) | 1 fails | 1 fails |
  | M6 the skip's condition `false` | 3 fail | 2 fail |

  Six mutants, six caught.
* **The mechanism** (read): `take` now decides before `store.put`, whose trim runs inside the put. A level picture
  whose whole is held is counted (`#count`) and acked, never put; a whole drops its own level picture first, so the
  put's trim at the budget never runs one entry too full. `#arrived`'s two drops are gone.

## Nothing else changed

`git diff 18b9189f2..761565c8a`: `client/view/controller.js` (the two lines moved into `take`, `#count` split out of
`#arrived`, `show` racing a level series' two parts), `controller.test.mjs` (four tests), `client/README.md`
§Deliveries (three lines: the late picture never stored; m3, the fill ratio's two windows; m2, the level decided at
boot) and `docs/lines/client.md`. No other file.

* **The default delivery** (*derived* from the diff): with no resolution preview `#level` is 0, so `#whole(i) === i`
  and `k === i`; both new branches in `take` are false, and `show` keeps `store.arrival(c)`. `#arrived` counts and
  emits the same things in the same order of effect. No timing owed, as the brief says.
* **The step change** is the fix's consequence, not scope creep: a late level picture is no longer put, so a step
  waiting on `arrival(i)` alone would wait for a frame never stored; it now settles on whichever part lands.
* **Side effect read, not a finding**: a skipped level picture is never `#forget`-ed from the store's owed list, so the
  next `want` differs and is sent; it carries the same misses the old put-then-drop would have sent (checked in a
  scratch run: after whole 0 then a late level 0, the want sent is `[1, 2, 3, 5, 6, 7]`).

## Gate

GATE OK in 698 s, EXIT 0 (*measured*): the full gate on the merged tree (`claude/eval-release` 8233112a7 is 761565c8a's ancestor, so
the merged tree is 761565c8a). Skips by name are in `gate.log` here (ingest venv and build, stacks end to end, cross-codec
arm and Firefox, nested workers, native painter and window, nginx).

## Fixtures and limits

Unit tests on a 4- and 10-frame rig with budgets of 2 and the store's own trim; the gate's 24-frame level check in
headless Chromium (SwiftShader) on a 4-core container. No `dbts_b1` browser run of the race, no phone, no real link,
no Firefox. B1's reachability on a phone (`dbts_b1`, 15 of 50 frames held) is FIX-REVIEW's reading, not rerun here.
