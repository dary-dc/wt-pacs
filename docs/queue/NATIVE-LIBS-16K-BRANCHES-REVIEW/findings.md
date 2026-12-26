# NATIVE-LIBS-16K-BRANCHES-REVIEW: findings (2026-12-26, blind)

Reviewed: PR 983 `claude/link-ring-lean-16k` at `05a0a0f5c` into `claude/link-ring-lean` (`fa0e58fd8`); PR 984
`claude/rust-app-trial-16k` at `d889fa5e5` into `claude/rust-app-trial` (`50b7ed665`).

## Against the brief
* (1) NDK: `link-ring-lean.yml` 27.1.12297006 -> 28.2.13676358, its only place on that trial; `rust-app.yml` names
  none and takes the newest listed (30.0.16248370 in the run). The other workflows still on 27.1 on these bases
  (compose, rn, app-client-cost, idle-session-redial, change-old-connection, app-shell-phone-cell) are raised on PR 938's branch.
* (2) `lab/devices/aligned_16k.py` and its test are byte-identical to `claude/native-libs-16k-pages` (git diff empty);
  one line before `adb install` in each `run.sh`, both under `set -euo pipefail`.
* (3) Runs read (measured, CI, ubuntu runner, x86_64 emulator image android-36): 51939733116 at `24bdfe796`, job
  160588601883 success, `NDK_VERSION: 28.2.13676358`, three lines `aligned ...app-debug.apk:lib/x86_64/libviewer_shell_carrier.so`;
  51939736118 at `d9bb4c5de`, job 160588644510 success, `NDK 30.0.16248370`, `aligned /tmp/rust-app.apk:lib/x86_64/libdecode.so`,
  `aligned /tmp/rust-app.apk:lib/x86_64/librust_app.so`. The heads differ from the run commits by `docs/lines/native.md` only (paths-ignored).
* Nothing outside the brief changed: per branch the workflow, `run.sh`, the two lab files, one gate step, the line doc.

## Mutants redone (this container, gcc/ld, Python 3)
* Script mutants against `aligned_16k_test.py`: PAGE 4 KB, LOAD check off, RELRO check off, zip offset off, exit forced 0,
  x86_64 not read: all killed. Survived: the RELRO overlap made to ignore PF_W (m4).
* Real ELF: a `.so` linked `-z max-page-size=4096` -> `UNALIGNED ...; LOAD align 0x1000` x4, exit 1; the same at 16384 ->
  `aligned`. Stored uncompressed in an APK at offset 0x4c -> also `stored at offset 0x4c, not 16 KB aligned`; under
  `set -euo pipefail` the next line (the install) is not reached.

## Simpler form looked for
None simpler: one existing checker reused, one line per run.sh, one NDK string. Pinning 984's NDK would be a second
choice the brief did not ask.

## Merged onto each base (scratch tree)
`docs/lines/native.md` 12 287 bytes (lean) and 12 274 (rust), within 12 288. `scripts/gate.sh --quick --no-browser`
stops at its prerequisites (no WASM build in the container; not installed, per the procedure): `gate-lean.log`,
`gate-rust.log`. By hand, both merged trees: `aligned_16k_test.py`, `comment_budget.sh`, `bash -n`, YAML parse,
`check_personal_paths.sh` pass (`byhand-*.txt`). CI's gate did not run (the PRs are not into `claude/release-v0`).

## Minors (for the gathering row; no fix row)
* m1 The gate step and the script's docstring point to `docs/app/evidence/native-libs-16k-pages.md`, absent on both
  bases until PR 938's branch reaches them.
* m2 Each workflow's trigger keeps naming its `-16k` branch after the merge: a stale name.
* m3 The check prints nothing and passes on an APK with no 64-bit library (PR 938's script): a lost library would pass.
* m4 No test has a read-only LOAD on RELRO's last page (the surviving mutant; false positives only).
* m5 `claude/rust-app-drag` descends from `claude/rust-app-trial`; it takes 984 only by a merge from its parent.

## Verdict
No blocker. ready to merge: claude/link-ring-lean-16k, 05a0a0f5c (into claude/link-ring-lean);
ready to merge: claude/rust-app-trial-16k, d889fa5e5 (into claude/rust-app-trial).
