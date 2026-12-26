state: done
started: 2026-12-26 12:46 UTC
heartbeat: 2026-12-26 12:49 UTC
by: gSRmTmWw
outputs: ledger 7a9e7c90f findings.md; reviewed PR 983 05a0a0f5c, PR 984 d889fa5e5

## Plan
Blind review of PRs 983 and 984 (NATIVE-LIBS-16K-BRANCHES), against its brief and §Reviews.
1. Diff each PR against its base: only the NDK line (983), `lab/devices/aligned_16k.py` + test as on PR 938's branch, the
   check before each install, the workflow's trigger; anything else is a finding.
2. Claims rerun: the check lines read from the cited CI runs' logs; `aligned_16k_test.py` run here.
3. Mutants redone: the check fed a 4 KB-aligned ELF (and a zip-unaligned entry) must fail by name; the check's call
   removed from run.sh must leave the workflow passing (shows the test is what guards it, named).
4. Simpler form looked for (e.g. NDK pinned in 984 too, a shared check).
5. Line-doc size merged onto each base. Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-26 12:48 UTC: 12:58 UTC: diffs read (only brief's files; aligned_16k.py/test = PR 938's), CI runs 51939733116/51939736118 read (aligned lines confirmed), script mutants 6/7 killed, real 4 KB .so and stored-unaligned APK fail, set -e stops install. Next: grep stray NDK 27, line-doc size merged on bases, gate, then result.
2026-12-26 12:46 UTC: claimed. Next: the brief.

## Result

Done. Blind review of PRs 983 and 984: no blocker. Findings: `docs/queue/NATIVE-LIBS-16K-BRANCHES-REVIEW/findings.md` (ledger, 7a9e7c90f).
* Diffs hold only the brief's changes; `aligned_16k.py` and its test are byte-identical to PR 938's branch.
* Claims rerun (CI, ubuntu runner, x86_64 emulator android-36, behaviour only): run 51939733116 NDK 28.2.13676358, three `aligned ...libviewer_shell_carrier.so`; run 51939736118 NDK 30.0.16248370, `aligned` libdecode.so and librust_app.so. Heads differ from the run commits by the line doc only.
* Mutants redone: 6 of 7 script mutants killed (survivor: RELRO overlap ignoring the writable flag, false positives only); a real .so linked at 4 KB pages and an APK storing it off 16 KB both fail by name, and `set -e` stops the install.
* Merged onto each base in a scratch tree: line doc 12 287 / 12 274 bytes, within; gate stops at its prerequisites (no WASM build here, not installed); the touched steps pass by hand. CI's gate did not run (not into claude/release-v0).
* Minors m1-m5 for the gathering row (a doc pointer absent until PR 938 lands, stale trigger names, an APK with no library passes, one test gap, rust-app-drag inherits by merge).
ready to merge: claude/link-ring-lean-16k, 05a0a0f5c
ready to merge: claude/rust-app-trial-16k, d889fa5e5
For the owner: both trial apps' native code is now built so that it loads on newer Android phones that use 16 KB memory pages, and each build checks this before installing. I re-checked the checker by feeding it a library built the old way: it refused it by name. Both changes are ready to merge.
