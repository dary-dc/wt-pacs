# APP-ROUTES-JOINED-2-REVIEW: findings (2026-12-28)

Blind review of `claude/app-routes-joined-2` at `4fc5afbd29` (draft PR 1094 into `claude/app-docs-gather`, which has not
moved since: 0 commits ahead). The reviewer wrote none of the work.

## Checks, each rerun here

1. **Every tip in, at its reviewed commit.** The 18 first-parent merges' second parents are, one for one, the heads of PRs
   1067, 1068, 1070, 1072, 1073, 1074, 1076, 1082, 1079, 1077, 1078, 1080, 1084, 1085, 1092, 1093, 1083, 1086 read by
   `gh api` now, and each equals the commit its review's status file names "ready to merge" (FEATURES-APPLE-QUIC-MOVES-REVIEW
   `5a13826999`, SHARED-RING-PER-PAGE-LIFE-REVIEW `768b60a389`, SCHEME-CHECK-RUNTIME-BUSY-REVIEW `21e8f00af6`, ... each
   read). PR 1069's head `602b2245ec` (ROUTE-A-PHONE-COST-JOINED-REVIEW's) is an ancestor, held by 1070. None moved.
2. **Nothing of 1090 or 1071.** No commit of `claude/iphone-scheme-check-stall..07a29782eb` (1090) nor of
   `claude/release-v0..c5a7ed4191` (1071, 44 commits) is an ancestor of the tip; `git cherry` finds none of 1090's patches
   applied by another commit.
3. **The crossing's test fails without the code it guards** (*measured*, `cargo test` in `lab/viewer-shell/android/carrier`,
   this container): 24 of 24 pass at the tip. Mutant A, `Ring::reset` zeroes `used` and `next` but keeps the dead life's
   `held` places: only `a_reset_ring_tells_full_only_for_the_new_lifes_places` fails (line 859, "the new page was told it
   holds the dead page's place"); the older reset test passes, so the new test is the only guard of this crossing.
   Mutant B, the reset keeps every place: it and `a_reset_ring_takes_its_whole_size_again` fail. The page's held count
   (`app-session.ts`, `holds` keyed by the gift) dies with its page; the shell drops a give-back from an ended life
   (`MainActivity.kt` 196, 1078's check with 1076's `optInt`).
4. **The relay carried into `lib.rs`** (1084, 1085): `lab/loopback-relay` 4 of 4 pass; with `whole-envelope.patch`
   applied the three tests the worker named fail, reverted clean. 1084's frame-head note is at `lib.rs` 416.
5. **Each corrected sentence traced.** The S23 cost's app was a debug build: the kit of run 51986699115 (commit
   `0d1ee9877f`) builds `page-whole.apk` with `lab/page-whole/cost/build.sh`, whose line 18 is `assembleDebug`; the
   device rows name that APK's sum. The named buffer's 1.29 × in 5 of 6: `iphone-named-buffer-link.md` 148–167, run
   52184899878. README, `decision.md`, `routes-compared.md`, `leanest-link-on-the-iphone.md`, `iphone-memory-doors.md`
   each say it in place with "corrected 2026-12-28"; no uncorrected "0.89 and 0.92" or "about Chrome's" left in
   `docs/app`, `docs/native`, `docs/client`. README says scroll and cine are read on an emulator only (337, 444).
6. **The kit.** Run 52317762382 (`route-a-phone-kit-2-joined`) ran at `6406546b0d`, success; `git diff 6406546b0 4fc5afbd29`
   touches only `docs/` (14 files). The artifact `route-a-phone-kit-2` downloaded here: `page-whole.apk`
   07a1e9937db0fd32…ed21083 and `page-whole-debug.apk` af0e532c0d255df1…de22c6e, the sums in the Result and in
   `dry-run-52317762382/kit-sums.txt`; its tables say 12 of 12 and 4 of 4 whole, misses [].
7. Comment budget ok; links 3 unresolved, the base's; line doc 12 216 B; TS transport tests pass.

## Blocker

**B1. A stray file outside every tip.** Merge `29899bbb42` (PR 1084's) commits `lab/loopback-relay/src/lib.rs.orig`, 443
lines, byte for byte the first parent's `lib.rs` before the frame-head port: a patch tool's backup. No reviewed tip has
it, nothing references it, no build reads it (not a module of the crate). It would reach the gather and `main` as a second,
stale copy of the relay. Fix: `git rm` it, and nothing else. Fix row APP-ROUTES-JOINED-2-FIX and its review appended.
Its removal changes no file the kit builds from, so the kit's artifact stands.

## Minor

* m1. Not run here, as for the worker: `gate.sh --quick` stops at prerequisites (no `transport_wasm_bg.wasm`; wasm-pack
  is not installed in this container and none was installed), so the transport contract on every implementation did not
  run (`client/contract/run.mjs` needs the wasm package for each implementation's process). CI's gate runs on no PR into
  this branch; it is owed on the gather's PR into the release.
