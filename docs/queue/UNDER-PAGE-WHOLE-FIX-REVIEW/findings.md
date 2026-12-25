# UNDER-PAGE-WHOLE-FIX-REVIEW: findings (2026-12-25)

Blind (this session wrote none of the work). Reviewed: `claude/under-page-whole-fix` `ba2b8b87c` (draft PR 920) against
`claude/under-page-whole` `e26cc3de0`; the code measured, `2d284cedd`, is the same as the tip's in `lab/` and `.github/`.
Brief: as §Reviews; rerun the mutant; check UNDER-PAGE-WHOLE-REVIEW's M1 closed.

## What was checked

* **The protocol before the run.** `3fd6ed061` (docs only, the protocol) is the parent of `2d284cedd`, the commit CI
  51840469224 ran (created 20:02:13 UTC); both pushed together, docs ignored by the workflow's trigger. Met.
* **The numbers recomputed** (*measured*, from the committed `rows.jsonl`, by this branch's `verdict.py`): `change`
  longest wait 224 / 178 / 459 ms, fill whole at 2 497 / 2 382 / 2 704 ms, nothing failed; `unwired` 30 005 ms, killed.
  The base run's rows at `de4753718` through the tightened check 8: 30 032 / 30 033 / 29 998 ms, all three fail, as the
  page says. Shots are not committed, so the picture checks were recomputed only for the rerun below.
* **The mutant rerun** (*measured*, behaviour only): the android job of CI 51840469224 rerun as attempt 2 at the same
  commit (one Android 36 emulator on a standard Linux runner, loopback servers, the same series; a runner's times, not a
  phone's). Every check passed, the picture checks included; `unwired` killed at **30 003 ms**; `change` 199 / 154 /
  399 ms, fill whole at 2.5 / 2.9 / 2.7 s; `opaque` and `drop` killed; `on-demand` passed in all 3 rounds. Rows:
  [`android-rerun-51840469224-attempt2/`](UNDER-PAGE-WHOLE-FIX-REVIEW/android-rerun-51840469224-attempt2/), recomputed
  from them with the shots: the same verdict. The iOS job was not rerun (its network change is not exercised).
* **Nothing outside the brief.** The diff is `whole.rs`, the Android and iOS callers, the visit script, `verdict.py`,
  one new workflow and the docs. The `retry` flag goes; a refused frame now leaves `pending` (without it a refused ask
  would redial for ever). Option (1), the simplest, is the form built.
* **M1 (a), an ask in flight at a session's end asked again: closed** (*theory*, from the code). The loop's head redials
  the view while `pending` is not empty and the exact series while `exact_pending` is not, each asking all of its set
  again (`whole.rs` 320–366); the lossless frame no longer waits for a second press.

## Blocker

**B1. M1 (b) not closed: an ask on a dead session still ends `serve`.** The brief's clause from UNDER-PAGE-WHOLE-REVIEW:
"an ask on a dead session redials instead of ending `serve`". Every `ask` and `fill` keeps its `?` (`whole.rs` 327, 330,
334, 351, 374, 384); `Session::ask` and `fill` are `write_all` on the control stream (`client/native/src/transport.rs`
83–107), which fails once the connection is lost. When the session dies without the system's news (an idle timeout, the
server's end, a path lost with no new default network) and an ask is read before `next()` reports the end, or when a
fresh session dies inside the redial's asks, `serve` returns `Err`: the view ends for the visit (`ended`, one `failed`)
and nothing dials again. *Theory*, from the code; no visit asks into a dead session, so neither run shows it. The fix
row's Result and page are silent on (b). Simplest form: on a failed `ask` or `fill` drop that session (`vs = None`, or
`es` with its decoder kept) and leave the frame in its pending set, so the loop's head dials again; no new flag.

## Minor (for the gathering row)

* **m1.** CI 51840469224's first attempt is red: `on-demand` round 3's step. Its log shows `show 1` sent twice and
  `show 0` never: the ArrowDown went in before the page's start-up show (on demand `drive.js`'s `filled()` returns at
  once). A start race in the driver, not the fix; attempt 2 passed. The page's wording ("counted two `show`s ... its step
  window also holds the page's `exactOnView`") names the window, not the cause.
* **m2.** A default network gained (Wi-Fi back) also sends `network`, which closes healthy sessions; mid-fill that costs
  a redial the reader did not need (*theory*; the runs had nothing owed by then).
* **m3.** An exact session that dials and then ends at once is dialled again with no pause (the view's dial failure
  waits 1 s); a loop only against a server that accepts and closes (*theory*).
* `docs/lines/release.md` is over its size on the target already (12 676 bytes), not this branch's.

Gate not run here (the fix row's container stopped at its prerequisites; a review that merges nothing). CI's gate did
not run on PR 920.

Not merged (the brief). Fix rows appended: UNDER-PAGE-WHOLE-FIX-2 and UNDER-PAGE-WHOLE-FIX-2-REVIEW.
