# PHONE-CHROME-BY-PACKAGE-FIX-REVIEW: findings (2026-12-25)

Blind review of `claude/phone-chrome-by-package-fix` at `0863c6284` (PR 914), its own diff `a81df4d24..0863c6284`
(7 files: the two scripts, `next-round.md` R3, three test files, `docs/lines/app.md`). No blocker.
Fixtures: this cloud container only: no emulator, no phone, no adb device. A fake `adb` on `PATH` (logs every call;
`getprop` answers empty as a phone, `1` as an emulator) and `devtools_test.py`'s fake `adb` and DevTools endpoint. CI did not run.

## Against the brief

* (1) `emulator_switch.sh:14` and `features-probe/android.sh:60` take the browser from `devtools.py package` before any
  `adb` call naming it; the `BROWSER` default and the fixed `com.android.chrome` are gone (`git grep com.android.chrome -- lab`
  now: `devtools.py:28`, the emulator constant; `README.md:13`; `release-on-android/emulator_chrome.sh:10`, judged safe by the
  previous review, `adb root` first).
* (2) R3 force-stops `"$BROWSER"`, the channel under test, with a pointer to `lab/phone/README.md`.
* (3) Tests added: `bench_read_test.py` (faster at the saturation count is undecided), `viewer_cells_test.py` `PhoneByPackage`,
  `handover_test.py` `RunByPackage`. All five touched test files pass (`devtools`, `viewer_cells`, `handover`, `bench_read`, `switches`).
* Nothing outside the brief changed; no simpler form seen: the fix is one line per script and removes two fixed names.

## Mutants redone (the previous review's survivors, 6 counting `handover.run`'s forward)

All killed: `bench_read.py` faster past the band at the saturation count counted as a gap (`abs(r - 1) > BAND`);
`viewer_cells.Phone` intent, version (`dumpsys package`), renderers' memory and forward each put back to `com.android.chrome`;
`handover.run`'s forward given `com.android.chrome`.

## Each script's first lines with a fake `adb` answering as a phone (measured, behaviour only)

| script | env | adb calls before the end | exit |
| --- | --- | --- | --- |
| `emulator_switch.sh` | `BROWSER` unset | `getprop ro.boot.qemu; getprop ro.kernel.qemu` only, then `STOP` | 1 |
| `features-probe/android.sh` | `CHROME=1` | the web view's flag file (`/data/local/tmp/webview-command-line`, the lab's own app), `getprop`, then `STOP` | 1 |
| `emulator_switch.sh` | `BROWSER=com.chrome.beta` | none from the package step (named: no probe); later steps not reached in 8 s | timeout |
| `features-probe/android.sh` | `CHROME=1`, as an emulator | `getprop`, `pm path com.android.chrome`, then the app's routes | timeout |

Nothing names a browser's package before the stop on a phone.

## Minors (for the minors row; no fix row)

* **m1** `features-probe/android.sh` takes no named package: `CHROME` there is a switch, so the stop's text "(--package, CHROME=)"
  does not say how to go on; the script's header says emulator only, so the stop is the right end. Wording only.
* **m2** (carried from the fix's result) `handover_test.py` defines `class FetchVerdict` twice; the second shadows the first.

## Gate

Merged `--no-ff` in a scratch tree onto `claude/release-v0` (`d05b85901`; PR 913 is not yet in it, so the merge brings it too): no conflict.
`scripts/gate.sh --quick --parts lab` on that tree: green in 194 s (`gate.log` here; skipped: the fetch rate test, no pydicom/numpy/FFmpeg; the link profile namespace test, no root). Product parts not run (no WASM build here). CI did not run.

ready to merge: claude/phone-chrome-by-package-fix, 0863c6284 (after PR 913)
