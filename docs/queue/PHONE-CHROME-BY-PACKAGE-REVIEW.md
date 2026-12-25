state: done
started: 2026-12-25 19:37 UTC
heartbeat: 2026-12-25 19:46 UTC
by: EGsFQq9T
outputs: docs/queue/PHONE-CHROME-BY-PACKAGE-REVIEW/findings.md; ready to merge claude/phone-chrome-by-package a81df4d24 (PR 913)

## Plan

Decided: whether `claude/phone-chrome-by-package` (PR 913, `a81df4d24`) is ready to merge into `claude/release-v0`, or which fix rows it needs.
1. Read the row's own diff `e5bccf9e4..a81df4d24` against its brief's (1) to (4).
2. List every `adb` call in `lab/` (the branch tip) that names a browser's package; for each, say whether a person's own browser could still receive it.
3. Rerun the new tests; redo a sample of mutants (both channel orders, the package check, no default on a phone, the verdict's three outcomes).
4. Look for a simpler form; check nothing outside the brief changed (diff stat against the merge base).
5. Run the gate (`--quick --parts lab` at least, the full gate if the container can), say CI did not run if it did not.
Ends "ready to merge: branch, commit" or appends fix rows and their reviews.

## Resume

2026-12-25 19:40 UTC: mutants redone: devtools 6/6 killed; bench_read 4/5 (faster at saturation survives); switches 2/2; viewer_cells Phone 0/4 (no test drives Phone with a package); next: decide fix rows, gate --parts lab, result
2026-12-25 19:39 UTC: diff read; adb calls listed (features-probe/android.sh hardcodes com.android.chrome with no emulator check); 4 test files pass; next: mutants, simpler form, gate --parts lab, result
2026-12-25 19:37 UTC: claimed. Next: the brief.

## Result

Done, blind review of `claude/phone-chrome-by-package` `a81df4d24` (PR 913, diff `e5bccf9e4..a81df4d24`): no blocker. Findings and the full listing: `docs/queue/PHONE-CHROME-BY-PACKAGE-REVIEW/findings.md`.
* Every `adb` call in `lab/` that names a browser's package is listed. The helper and its five callers (`viewer_cells.py`, `switches.py`, `handover.py`, `run.sh`, `bench.sh`) reach only the package named, or an emulator's own Chrome. On a phone with none named, they stop.
* F1: two emulator scripts still default to `com.android.chrome` without checking for an emulator. They act on it before any check: `emulator_switch.sh` (`BROWSER` unset: force-stop, debug app, grant) and `features-probe/android.sh` (fixed name: force-stop, intent). One phone doc (`docs/phone-rows/next-round.md` R3) does the same. The diff did not cause this, but brief item (3) is not yet true of `lab/`.
* Rerun: the four test files pass; `gate.sh --quick --parts lab` green (`gate.log`). The full gate was not run (no WASM build here); CI did not run. The branch merges onto `claude/release-v0` `9c7399ff8` without conflict, and the line docs stay within size. A4 recomputed by hand: *undecided*, as claimed.
* Mutants: 18 redone, 13 killed. 5 survived, all test gaps where the code reads right: `bench_read.py` faster at the saturation count (m1); `viewer_cells.Phone` ×4 and `handover.run`'s forward, which no test drives (m2).
* Action: PHONE-CHROME-BY-PACKAGE-FIX (F1, m1, m2) and its review appended. Fixtures: this container only, a fake `adb` and a stand-in DevTools endpoint; no emulator or phone. Line doc not touched: a review has no branch of its own.
ready to merge: claude/phone-chrome-by-package, a81df4d24
For the owner, in plain words: the change does what it says. The lab's main scripts now check which Chrome they are talking to and stop rather than touch yours. Two emulator-only scripts and one old phone note can still close your own Chrome if they are run with a phone plugged in. A small follow-up row fixes that and adds the missing tests.
