state: done
started: 2026-12-25 20:07 UTC
heartbeat: 2026-12-25 20:14 UTC
by: iGmkvkBo
outputs: claude/phone-chrome-by-package-fix, 0863c6284, PR 914

## Resume

2026-12-25 20:09 UTC: step 2 pushed (1c0f43877): m1, m2 tests; the review's survivors all killed; next: line doc, gate, draft PR into claude/release-v0
2026-12-25 20:08 UTC: step 1 pushed (5e047701e): both scripts take the package from devtools.py package, R3 names $BROWSER; next: m1 test in bench_read_test.py, m2 tests for viewer_cells.Phone and handover.run
2026-12-25 20:07 UTC: claimed. Next: the brief.

## Result

Done: `claude/phone-chrome-by-package-fix` at `0863c6284`, draft PR 914 into `claude/release-v0`, stacked on PR 913 (`a81df4d24`, merge it first).
(1) `emulator_switch.sh` and `features-probe/android.sh` take the browser from `devtools.py package` before any adb call naming it; removed: the `BROWSER` default and the probe's fixed `com.android.chrome`. (2) `next-round.md` R3 force-stops `$BROWSER`, the channel under test.
(3) Tests: a faster load at the saturation count is undecided (`bench_read_test.py`); `viewer_cells.Phone` and `handover.run` against `devtools_test.py`'s fake adb reach the named package only. Mutated: the review's survivors (bench_read faster-at-saturation; Phone's intent, version, renderers' memory, forward; handover's forward) each fail now.
Fixtures: this cloud container only; no emulator, no phone. Measured (behaviour, fake adb): both scripts answering as a phone stop at the package step, only `getprop` (and the probe's web-view flag file) sent; as an emulator the probe names `com.android.chrome`.
Gate: `scripts/gate.sh --quick --parts lab` green (`docs/queue/PHONE-CHROME-BY-PACKAGE-FIX/gate.log`); product parts not run (no WASM build here). CI did not run; `app-features-probe.yml` not run on the branch. Merged onto `claude/release-v0` in a scratch tree: no conflict, no line doc over its size.
Minor seen, not acted on (no test lost): `handover_test.py` defines `class FetchVerdict` twice; the second holds all 22 of the first's tests, so the first is dead duplicate text for the minors row.
For the owner, in plain words: two test scripts could still close and reconfigure a person's own Chrome if run with a real phone plugged in. They now ask the shared helper which browser to use, and on a phone that helper refuses unless you name the test browser. The new tests prove the other scripts talk only to the browser you named.
