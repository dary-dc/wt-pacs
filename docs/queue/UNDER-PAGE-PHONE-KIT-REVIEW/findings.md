# UNDER-PAGE-PHONE-KIT-REVIEW: findings (2026-12-26)

Blind review of `claude/under-page-phone-kit` at `cbda7ffd8` (draft PR 961 into `claude/paint-under-page-android`) against
its brief and plan. The reviewer wrote none of the work. Read: `docs/native/evidence/paint-under-page.md` §The phone,
`lab/viewer-shell/android/phone.py`, `kit.sh`, `UnderActivity.kt`, `under/under.js`, the workflow; CI run 51899374500
(jobs series, android, kit, rehearsal: all `success`) and its artifact `under-page-phone-rehearsal`.

**Fixtures and limits.** The rehearsal's rows: one x86_64 emulator (`android-36;google_apis`, swiftshader, fixed 60 Hz),
`dbts_a1` (56 frames), 8 visits. Nothing here ran on a phone or on arm64; every phone statement below is *theory*.

## Checked and holding

* **Recomputed** (*measured*, the rehearsal's `rows.jsonl` through `phone.py`'s own `table`): app 96 steps, median
  187.0 ms, p90 261.2 ms; page 96 steps (11 from two presents), median 92.5 ms, p90 143.3 ms; period 16.67 ms. The page's
  table matches.
* **Start**: the same event in both arms: the activity's `dispatchTouchEvent` reads the MotionEvent's event time
  (`UnderActivity.kt:117-120`) before either arm's code runs; the move's show is matched by the page's own count of
  `pointermove` (`under.js:97,104`). Moves 0.6 s apart are past the input resampler's 20 ms window (*theory*, from
  AOSP's `InputConsumer` constants), so the event time is the injection's in both arms.
* The APK's digest check works (a stub `adb` from an empty folder: `install -r kit/viewer-shell.apk` reached after the
  SHA256SUMS check). The trial's `android` job passed at `eaea55add` with both mutants killed (job conclusion read).
* Nothing outside the brief changed: the `serve.sh` and `MainActivity.kt` edits only move code (`site`, `isolate`) for the kit.

## Blockers

**B1. The phone commands do not run from an empty folder.** Followed word by word: an empty folder, the kit unzipped
into `kit/`, then `python3 -I lab/viewer-shell/android/phone.py kit out 1` → `can't open file
'…/empty/lab/viewer-shell/android/phone.py': [Errno 2] No such file or directory`, exit 2. The artifact holds only
`viewer-shell.apk`, `SHA256SUMS`, `build.txt` (workflow lines 195-201); the page says the driving machine "needs only
`adb` and Python 3" and names no checkout, nor the commit `phone.py` must match. The rehearsal ran inside the checkout,
so it could not show this. *Simplest fix:* `kit.sh` copies `phone.py` into the kit, its digest in `SHA256SUMS`, and
the commands become `python3 -I kit/phone.py kit out <part>`; rehearse them from an empty folder.

**B2. The two arms do not stop at the same event.** Arm `app` stops at the SurfaceView's present, which carries only
the picture (one present a step in all 96). Arm `page` stops at the **last** of up to two presents of the window, on
the premise that the first may lack the picture; no reading shows which present carries it. *Measured* (rehearsal,
page visit 1): in the 11 two-present steps the first present lands 70-177 ms after the move, in the range of the
one-present steps (86-146 ms), and the second 38-138 ms after the first, not one refresh. Either order fits these
rows. If the first is the picture's, the page's time is high by 38-138 ms in those steps, which narrows app less page
and leans the verdict to **P**. *Fix, simplest first:* (a) read both: the page's step from its first and from its last
present, the verdict given under each, and **P** or **Q** claimed only where they agree; (b) find what the second
frame is (the page writes the hidden slider before the paint and the number after it, `under.js:91,99`: a timed visit
writes neither) and then count exactly one present a step in both arms, void otherwise.

**B3. The refresh the verdict compares with is read after the steps, not during them.** `latency()` runs after
`timed.json`, and `--latency`'s first line is the display's period at the moment of the dump (`SurfaceFlinger::dumpStats`,
as the page cites it). The S23's panel is adaptive (*theory*: its idle rate is below its touch rate); a period read
when the finger has lifted can be twice the one the steps ran at, and doubles the P threshold. The emulator runs at a
fixed 60 Hz, so the rehearsal could not show it. *Fix, simplest first:* read the period inside the swipe (one
`dumpsys SurfaceFlinger --latency` between two moves of the same `adb shell` command) and compare with that; or have
the owner set the display to one fixed rate for the sitting and record it in the first row.

## Major

**M1. The pre-registered part rule is not in the table.** "A part with more than 2 void visits is reported and not
counted" (§The phone, Void rule): `table()` (`phone.py`) counts every non-void visit of every part, with no part
grouping. *Fix:* group by `part`, drop a part with more than 2 void visits, report it.

## Minor

* m1. The 15-minute limit is not enforced: each visit can wait 120 s for `ready.json` and 60 s for `timed.json`;
  `phone.py` prints the part's minutes only. Stop the part at 15 minutes, or print the overrun as the protocol words it.
* m2. The p90 is `ms[int(0.9 * (n - 1))]`, one rank below nearest-rank at n = 288; say which in the table.
* m3. The arm64-v8a painter is built, never run: the sitting is its first run (stated in the page; no CI arm64 Android
  emulator was tried).

Verdict: **not ready**; B1-B3 and M1 go to UNDER-PAGE-PHONE-KIT-FIX on the same branch, then its review.
