# PAGE-DIALS-AT-CHANGE-REVIEW: findings (2026-12-26)

Reviewed blind: `claude/page-dials-at-change` at `a115ef76b` (PR 921, draft into `claude/release-v0`), written by session
`dsaZwaYN`; this review wrote none of it. Against the brief, its plan, and §Reviews of `docs/queue-measure-2026-12-22.md`.

## What holds

* **The change.** `networkChanged()` dials at a `change` (or `online`) to a type that is new and not `none`, for every
  page, with the session open or not; an unknown type only ends a refused dial's wait, as before. The simplest of the
  brief's three options, and it removes a flag. The unit tests pass on the branch and on the scratch merge.
* **Mutants redone** (`mutants-2026-12-26.txt`): the dial dropped, a dial only once the session closed, an unknown type
  counted, `none` counted: each fails the tests.
* **Pre-registration.** §6 of `docs/transport/evidence/redial-after-a-drop.md` committed at `969e91bcf` 2026-12-25
  20:52:46 UTC; the counted run 51847474797 started 21:01:54 at `5815f9051`, whose only change to §6 since `969e91bcf` is
  the dry run's note and `on_dial.py` (the measure §6 already defined in prose), and whose workflow change is `ROUNDS` 1→8.
* **Numbers recomputed from the committed rows** (`on_dial-recomputed.jsonl`, `native_gain-read-recomputed.txt`), with
  `on_dial.py` and `native_gain.py read` pinned at `1f6ab321c`: byte-identical `on_dial.jsonl` (16 of 16 *on the dial*;
  closed 182–352 ms, `change` 305–433 ms after the drop); loss fill 219–403, loss read 1–371, jump 13–309, back 18–229
  (115, 140, 172, 189, 229 over 100: 5 of 8), re-dials 1 a fill try and 2 a read try in 8 of 8. The as-shipped side
  from `1f6ab321c`'s counted rows: 3 *kept* of 16 (fill rounds 0, 1; read round 3), back −6–27, loss read 30–981,
  loss fill 216–3084. "About 4 %" is (13/16)^16 = 0.036 (*derived*). Every number in §6's table matches.
* **Claim inside its fixtures.** §6 says the change never acted at a loss in this run and that its path rests on the unit
  test; the times are labelled the emulator's. The lab page's new `jump=` is `claude/native-gain-android`'s `0af154c22`
  verbatim, needed by the pinned `native_gain.py` (its `page_url`); not outside the brief.

## Blockers

**B1. The removed option still has callers in a lab cell.** `lab/session-survival/switches_dry.sh` line 45 defaults to
`--arm redial=change=redial --arm "failure=change=redial&follow=failure"`. `page.js`'s `option()` refuses a bad value only
for the keys it reads, so with `change` gone the query key is ignored: the dry run would write rows labelled `redial` and
`failure` that are the client as it is and `follow=failure`. `lab/session-survival/README.md` lines 101–163 still document
`change=redial|recycle` and give a command with those arms. (`switches_test.py` and `emulator_networks_test.py` use the
strings only as parsing fixtures; they may stay or be renamed.) Fix: drop or rename the arms; README in place.

**B2. At the branch's target the recycle path is left with no caller, and the branch conflicts with it.**
`claude/release-v0` at `2c2fc1849` retired `recycleAtBytes` (`721de13b7`), so the `networkChange: "recycle"` arm this
branch removes was `recycle()`'s last trigger. A scratch merge (`--no-ff`, conflicts in `client/transport/consumer.js`,
`client/transport/downloader.test.mjs`, `lab/session-survival/page.js`, `scripts/settings-owners.txt`, resolved by hand)
passes the unit tests, the comment budget and the line-doc size, but leaves `recycle()`, `startRecycle()`, `recycling` and
the `recycledAt` stamps (`downloader.js` 52, 62, 673–686, 1123) with no caller; the tip's own
`aRecycleAsksOnlyWhatIsOwed` drives it only through `networkChange: "recycle"` and goes with it. §6's sentence "the
`recycle()` it called stays for `recycleAtBytes`" is false at the target. Fix: merge the tip into the branch, remove the
recycle path and what only it feeds (the `recycledAt` field in the telemetry reply and `consumer.js`'s `null` for it,
`client/contract/ask-during-fill.html`, `client/contract/dispatch-rig.ts`, `lab/session-survival/page.js` and `fetch.js`,
`client/README.md` 524–597), keep `reaskOwed` (the re-dial uses it), and correct §6's sentence in place.

## Minors

* m1. `docs/app/decision.md`'s row for the page's dial keeps "`networkChanged` 10 and two flags, `"redial"` and
  `"recycle"`" in its middle cell beside the correction; `docs/lab-only-in-the-product.md`'s row keeps the line range
  `downloader.js:700–708` of a flag that is gone.
* m2. The fix's own path (a session kept open at the change) was not seen on the emulator (0 of 16 kept); it rests on the
  unit test. `NATIVE-GAIN-ANDROID-FIX` runs this page as a fifth arm if done by its rerun and may see it; no row of its own.
* m3. The cost at Wi-Fi's return (back 115–229 ms in 5 of 8 reads, an emulator whose cellular stays up) is the brief's
  chosen option's, named in §6 and left to the owner with a phone run; nothing in this queue runs on a phone, so none is
  queued here.

## The gate

`gate-merged.log`: the whole gate stops at its prerequisite in this container (no WASM build; nothing installed). On the
scratch merge the comment budget, settings owners, line-doc size, both client unit tests pass; the link check's 3
unresolved are the same 3 on `claude/release-v0` alone. CI's gate on PR 921 at `a115ef76b`: run 51850832637, success
(the merge ref of 2026-12-25, before the tip moved).

Not ready to merge: PAGE-DIALS-AT-CHANGE-FIX and its review appended.
