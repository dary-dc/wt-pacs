state: done
started: 2026-12-23 07:04 UTC
heartbeat: 2026-12-23 07:34 UTC
by: yQ7bCLUk
outputs: claude/app-trial-react-native, c53d696d6, PR 720

## Resume

2026-12-23 07:16 UTC: rerun 51272740727 at 612e43a35: series done, android and ios running; gate --quick on the merged tree stops at prerequisites (no WASM client build here); next: rows into docs/native/evidence/react-native-app/run-51272740727-612e43a35/, dated section, Podfile.lock
2026-12-23 07:09 UTC: 0bab35b0b pushed (page wording M1 m1 m2 m4 n1 n3); merged-tree checks: drift empty, budget ok, line docs ok, no personal path, links 3 as base; gate --quick running in /tmp/claude-0/merge; rerun 51272740727 running; next: its rows as a dated section, Podfile.lock committed
2026-12-23 07:08 UTC: 612e43a35 pushed (uploads, Xcode pin, collectThread); rn-app run 51272740727 running at 612e43a35 = the repeated run; next: page edits M1 m1 m2 m4 n1-n3, then the run's rows as a dated section; gh api repos/dary-dc/wt-pacs/actions/runs/51272740727
2026-12-23 07:06 UTC: B1 pushed 8aa4761c7 (lab lock drift empty, android.rs on jni 0.22.4, host-checked in a stub crate); next: m2 rename, m3 upload .rgba/.samples, wording M1/m1/m4/n1-n3, then rn-app.yml repeated
2026-12-23 07:04 UTC: claimed 07:05; B1 first: cargo update --precise in lab/ for lab_lock_follows_root()'s crates, jni 0.22.4 in lab/rn-app/core; then rn-app.yml repeated
2026-12-23 07:04 UTC: claimed. Next: the brief.

## Result

B1 closed on `claude/app-trial-react-native` at `8aa4761c7`: `lab/Cargo.lock` brought to the root lock's versions by `cargo update --precise` (wgpu and naga 30.0.1, indexmap 2.14.2, jni 0.22.4 and the rest; windows-sys 0.45 gone); no crate failed to resolve. `android.rs` moved to jni 0.22's `EnvUnowned`/`with_env` (it also catches panics now); checked by building it host-side in a stub crate, since this container has no Android NDK.
On the branch merged onto `claude/release-v0` (scratch merge `9842f94a6`): `lab_lock_follows_root()` returns `[]`, the comment budget is ok, the line docs are under 12 288 bytes, there are no personal paths, and the links show the same 3 unresolved as the base. `scripts/gate.sh --quick` stops at its prerequisites here (no WASM client build), and `dep_audit.py`'s cargo-audit step was not run (not installed). Log: `docs/queue/APP-TRIAL-REACT-NATIVE-FIX/gate.log`.
I repeated rn-app.yml as CI run 51272740727 at `612e43a35`. All three jobs are green and all 6 visits pass: 56 of 56 frames exact, paints and screens 0 bytes different. Each visit's `.rgba` and `.samples` is uploaded with its SHA-256 (m3). Xcode 16.4 is chosen, the emulator's version is recorded and Podfile.lock is committed (m4). M1 was answered by wording, not a new step: the second change carries no frame. The page also now gives m1 per visit, the `collectThread` rename (m2) and n1–n3.
Run 51277170714 at `c53d696d6` (the one with the committed Podfile.lock) was still running when this row ended. It is not a counted run.
For the owner: the dependency mismatch that would have failed the release gate is fixed. A second run gave the same exact results on both systems, and the page now says plainly that the Wi-Fi-back switch was a reconnection with nothing left to fetch.
