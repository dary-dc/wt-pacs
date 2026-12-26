state: done
started: 2026-12-26 11:13 UTC
heartbeat: 2026-12-26 11:36 UTC
by: PcK6zRoH
outputs: claude/link-ring-lean-16k 05a0a0f5c PR 983; claude/rust-app-trial-16k d889fa5e5 PR 984

## Resume

2026-12-26 11:16 UTC: runs 51939733116 (link-ring-lean) and 51939736118 (rust-app) in progress; local gate stops at its prerequisites (no wasm-pack in the container, not installed per procedure): aligned_16k_test, comment budget, bash -n, yaml parse run by hand, all pass; next: read the runs' check lines
2026-12-26 11:15 UTC: pushed claude/link-ring-lean-16k 24bdfe796 (PR 983) and claude/rust-app-trial-16k d9bb4c5de (PR 984); next: read the runs of link-ring-lean.yml and rust-app.yml on them (gh api repos/dary-dc/wt-pacs/actions/runs?branch=...), gate on each
2026-12-26 11:13 UTC: claimed. Next: the brief.

## Result

Done. Two draft PRs, one into each trial branch:
* #983 `claude/link-ring-lean-16k` at 05a0a0f5c into `claude/link-ring-lean`: `link-ring-lean.yml` NDK 27.1.12297006 -> 28.2.13676358; `lab/devices/aligned_16k.py` and its test (as on PR 938's branch) run on the APK before each install in `lab/viewer-shell/android/run.sh`; the gate step as on PR 938.
* #984 `claude/rust-app-trial-16k` at d889fa5e5 into `claude/rust-app-trial`: the same check before the install in `lab/rust-app/android/run.sh`; NDK left as the workflow picks it (newest offered).
* Each workflow's trigger also names its new branch; no other workflow changed.
Measured (CI, GitHub ubuntu-24.04 runner, x86_64 emulator image android-36, one push each, behaviour only):
* run 51939733116 (job 160588601883, NDK 28.2.13676358, a [setup] round): 3 installs, `aligned ...app-debug.apk:lib/x86_64/libviewer_shell_carrier.so` each time; the visits pass.
* run 51939736118 (job 160588644510, NDK 30.0.16248370): `aligned /tmp/rust-app.apk:lib/x86_64/libdecode.so`, `aligned ...librust_app.so`. The APK holds no other library, so Skia's prebuilt part is linked into `librust_app.so` and read with it (*derived*).
Raw lines: `docs/queue/NATIVE-LIBS-16K-BRANCHES/check-*.txt` on the ledger. Scope: x86_64 only (the trials build no arm64 library); a static check of the ELF headers and zip offsets, no run on a 16 KB image.
Gate: the local run stops at its prerequisites (no wasm-pack in the container; not installed, per the procedure); run by hand and passing: `aligned_16k_test.py`, `comment_budget.sh`, `bash -n` of both scripts, YAML parse; line-doc size within 12 288 bytes on both. CI's gate did not run (PRs not into `claude/release-v0`).
Nothing found to fix: no library refused, none owed.
For the owner: newer Android phones use 16 KB memory pages, and an app whose native code was built for 4 KB pages fails to load on them. Both trial apps now build their native code so that it loads on such phones, and each build checks this before installing; both passed.
