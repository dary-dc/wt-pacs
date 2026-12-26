# UNDER-PAGE-PHONE-KIT-FIX-REVIEW: findings (2026-12-26)

Blind review of `claude/under-page-phone-kit` `cbda7ffd8..abc82e0b8` (draft PR 961 into `claude/paint-under-page-android`)
against `docs/queue/UNDER-PAGE-PHONE-KIT-REVIEW/findings.md` and the fix row's brief. The reviewer wrote none of the work
under review. Nothing ran on a phone.

**Fixtures and limits.** CI run 51940657295 at `4201d0ad8` (jobs series, android, kit, rehearsal: all `success`); its artifacts
`under-page-phone-kit` and `under-page-phone-rehearsal`. The rehearsal: one x86_64 emulator (`android-36;google_apis`, fixed
60 Hz), `dbts_a1` (56 frames), one part of 8 visits. `4201d0ad8..abc82e0b8` changes only `docs/`, so that run covers the code
at the tip. A stub `adb` (records its calls, answers only `install`) here; every phone statement is *theory*.

## The four findings

* **B1 closed** (*measured*, here). An empty folder, the kit artifact unzipped into `kit/` (`viewer-shell.apk`, `phone.py`,
  `SHA256SUMS`, `build.txt`), `ls -A` → `kit`, then `python3 -I kit/phone.py kit out 1` with the stub `adb`: the digests pass,
  `adb install -r kit/viewer-shell.apk` is called, then the first visit's `am force-stop` (the stub refuses it, exit 1).
  One byte appended to `kit/phone.py`: refused before any `adb` call. The kit's `phone.py` is byte-identical to the tip's;
  `build.txt` names `4201d0ad8`. CI's rehearsal job has no checkout and runs the same command from `$RUNNER_TEMP/empty`.
* **B2 closed as (a)** (read; *measured* on the rows). `under.js` no longer calls `follow` nor writes the number when
  `loaded` (set only with `timed`; `filled()` returns an object, so it is truthy in every timed visit); the touch path reads
  `current()`, not the slider, so the change moves no step. The page arm still presented twice in 7 of 94 steps, so (b)
  does not hold and the fix kept both readings: `steps()` gives the first and the last present, `table()` gives a verdict
  only when both agree. Recomputed from the rows: the 7 two-present steps' second present 16.8–86.5 ms after the first
  (the page: 17–87 ms).
* **B3 closed** (read). `swipe()` puts `dumpsys SurfaceFlinger --latency | head -n 1` (no layer: the period only) in the same
  `adb shell` command, after the 12th counted move and before the 13th, the finger down; `table()` compares with it.
  The commands name the S23's Motion smoothness setting.
* **M1 closed** (read, tested). `counted_parts()` groups by part, leaves out a part with more than 2 void visits or without
  its 8 visits in order, and `table()` names it. m1 (no visit started past 15 minutes, waits cut there) and m2 (nearest-rank
  p90, `ceil(0.9 n) - 1`) as the findings asked.

## Recomputed

`table()` of the kit's own `phone.py` over the rehearsal's `rows.jsonl` equals the artifact's `table.json`, and an
independent count from the rows agrees (*measured*, emulator, not a phone's): app 95 counted (0 two-present), 1 void;
page 94 (7), 2 void; from the first present 206.3 / 336.5 ms (app) and 92.4 / 120.0 ms (page), from the last 206.3 / 336.5
and 92.5 / 126.2 ms, median / p90; period 16.67 ms in all 8 swipes; verdict Q under both. The page's table matches. The 3
void steps are each a visit's step 1 (`not one show`), as the page says.

## Mutants

`phone_test.py` passes (7 claims, here and in CI's kit job). The trial's `opaque` and `drop` are killed in the run's
`android` job (`killed before.pictureThrough …`, `killed before.everyShowPainted …`). Twelve mutants of my own on
`phone.py`: 7 killed (agreement dropped, the period read after the finger lifts, three presents counted, only the APK
checked, the old p90, the first read from the last present, …); 5 survive, below.

## Nothing else changed

The diff touches `kit.sh`, `phone.py`, `phone_test.py`, `under.js`, the workflow (the test step, `phone.py` in the
artifact, the rehearsal from an empty folder), the evidence page and the line doc: all within the brief. Comment budget
ok on the four code files.

## Minor (none blocks)

* m1. Test gaps (mutants that survive): the part rule's boundary (`> 2` mutated to `>= 2`, and the same for a visit's void
  steps): no test has exactly 2; the visits' order (`!= ORDER` mutated to a count) and the 15-minute stop are untested.
* m2. The verdict's refresh is the **longest** period of the **page** arm's swipes; mutating it to the shortest, or to the
  app arm's, survives, since the rehearsal and the tests hold one period. On a phone whose rate moves between visits the
  longest leans to P (*theory*). The table lists each arm's periods, so a reader can see it; a stricter form names no
  verdict when the periods read differ.
* m3. `device()` records `peak_refresh_rate` and `min_refresh_rate` (`Settings.System`); a Samsung phone may keep Motion
  smoothness under another key (*theory, unverified*), so the first row may not hold the S23's setting; the owner noting
  it by hand covers it.

Verdict: no blocker. ready to merge: claude/under-page-phone-kit, abc82e0b8 (not merged here: the row says not merged).
