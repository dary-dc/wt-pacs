state: done
started: 2026-12-25 20:25 UTC
heartbeat: 2026-12-25 21:00 UTC
by: sBn2S8uH
outputs: claude/rust-app-trial, 50b7ed665, PR 901

## Resume

2026-12-25 20:59 UTC: Fit measured and pushed (run 51843867629 rows, lavapipe arm): emulator's GPU, not the painter; no painter fix row. Next: line doc date, final gate check, ledger done.
2026-12-25 20:46 UTC: At 5bef29211; gate lab,native OK (log pushed); CI run 51843867629: both apps built from lab/rust-app's own lock, visits running. Next: download artifacts, node lab/rust-app/verdict.mjs on each, write §Fit + verdict/plain words, commit rows.
2026-12-25 20:32 UTC: At 5bef29211. Full gate stops at its prerequisites (no WASM client: wasm32 target and wasm-pack absent, not installed by rule); running gate --parts lab,native; line docs, comment budget, lab_lock_follows_root checked by hand. Waiting on CI rust-app run 51843867629 for the fit rows.
2026-12-25 20:32 UTC: Code and docs pushed to 5bef29211 (B1, M3, fit visit, merge, M2, m1 m2 m5 m6). Running: gate.sh (log to /tmp/wt-ledger/docs/queue/RUST-APP-TRIAL-FIX/gate.log), CI rust-app run 51843867629 on 4d2af95a2. Next: read the fit rows from its artifacts (verdict.mjs), write §Fit and the verdict/plain words, open nothing new (PR 901 exists).
2026-12-25 20:31 UTC: Pushed c556e723a (B1), M3 verdict drag, fit visit, merge of release-v0 (5711f9c8d), line doc 12281 B (4d2af95a2). CI rust-app run on 4d2af95a2 in flight. Next: gate.sh in parallel; docs page M1/M2/M3/m1 m2 m5 m6; read the run's fit rows.
2026-12-25 20:26 UTC: B1 pushed c556e723a (own workspace+lock; lab_lock_follows_root [] here, 47 on 24ee286bb). Next: M3 verdict.mjs drag from layout, M1 fit step in app+runners+verdict, then docs M1/M2/m*, merge release-v0, trim line doc, gate.
2026-12-25 20:25 UTC: claimed. Next: the brief.

## Result

Done on `claude/rust-app-trial` at `50b7ed665` (draft PR 901 into `claude/release-v0`).
B1: `lab/rust-app` is its own workspace and lock, named in `dep_audit.py`'s `LAB_LOCKS`; `lab/Cargo.toml` and `lab/Cargo.lock` are the release's again. `lab_lock_follows_root()` gives [] on the branch and 47 on `24ee286bb`. Both apps built from the new lock in CI run 51843867629 (on `4d2af95a2`).
M3: `verdict.mjs`'s drag check now holds only within 3 frames of where the drag lets go: frame 28 for the swipe, 33 for iOS's own press. Mutated by restoring `i > 0`, which passes attempt 2's plain visit (frame 1), and by moving the target, which fails iOS's frame 35. Run 51843867629: Android's plain visit fails on the drag alone (0 against 28); iOS's holds (35).
M1 (measured, behaviour only): a fit visit, reported only. The fitted paint is 2 codes off at 1080 px and 4 at 586 px on the Android emulator (SwiftShader), and 1 on iOS. Our painter on lavapipe, with the same samples and display, is within 1 at every size. So the excess comes from the emulator's GPU, not the painter, and no painter fix row is needed. The page and its plain words now say what the 1:1 crop shows (57 % of the frame upright, 17 % turned).
M2, m1, m2, m5, m6 are on the page. m3: `claude/release-v0` merged in, and `docs/lines/native.md` is 12 281 bytes.
Gate: CI's gate did not run on PR 901. Locally, `gate.sh --parts lab,native` passes (log in `docs/queue/RUST-APP-TRIAL-FIX/gate.log`). The product part stops at its prerequisites: there is no WASM client here (no wasm32 target or wasm-pack), and none was installed. I ran these product steps by hand: comment budget, line docs, personal paths and notices pass. The link check shows 3 unresolved links, the same 3 as on the release's tip. Mesa lavapipe was installed in this container for the M1 arm only, after the gate log.
Nothing else is to be done: the missing fit, zoom and pan and the slider's unseen track belong to this lab window, not the product. They wait on whether the route is built.
