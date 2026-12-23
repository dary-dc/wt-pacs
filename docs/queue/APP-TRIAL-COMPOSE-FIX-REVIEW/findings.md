# APP-TRIAL-COMPOSE-FIX-REVIEW: findings

Blind review (this session wrote none of the work) of PR 734, `claude/app-trial-compose` at `91cd4ac4e`, against
APP-TRIAL-COMPOSE-FIX's brief and plan, `docs/queue/APP-TRIAL-COMPOSE-REVIEW/findings.md` (B1, m1–m3, n1) and §Reviews
of `docs/queue-measure-2026-12-22.md`. 2026-12-23. The diff read: `3d25f708c..91cd4ac4e`, 9 commits.

## Held

* **The protocol came first.** The declaration (§The iOS screen's cause, declared) is in `2c5b4acd0` (10:10:40 UTC),
  the parent of `d70d3d68e`, whose run 51306140395 was created 10:10:47; no other run of `compose-app.yml` on the branch
  lies between the earlier review's `ca6375dbb` run (51298676926) and it. The section's 21 lines are byte-identical at
  `2c5b4acd0` and `91cd4ac4e`. *Taken into the build* is in `e6ac5addc` (10:41:19), before run 51312043180 (10:41:24),
  and unchanged since.
* **The rows are the runs'.** Both `compose-app-ios` artifacts downloaded: every committed file is byte-identical to
  the artifact's but `variants.txt`, which differs only by the `/tmp/` prefix stripped from two paths; `sums.txt` checks
  12 of 12 in each artifact.
* **The numbers recompute** (*measured* here, on the artifacts). The screen table: `screen-<copy>/screen.json` read
  390 × 844 (`nativeBounds` 1170 × 2532) for base, plist, minos and 393 × 852 (1179 × 2556) for sdk in the first run;
  393 × 852 for all four in the fix's run; `variants.txt` records sdk 15.5 / 15.5 / 15.5 / 18.5, then 18.5 for all; the
  plist copy carries `DTSDKName` iphonesimulator18.5 and the other keys. `screen-fits.txt`: `sdk`, then `base`, so the
  visits ran where the protocol said. `verdict.mjs` as committed on both artifacts (with `visit.json` rebuilt from the
  run's `dbts_a1.metadata.json` as `serve.sh` writes it): 4 of 4 visits pass, C6 0 bytes differ in a 1179 × 2556 shot
  at (0, 300). The earlier review's `fit.py` on all four screenshots: 0.000 / 3.754 / 3.923, as the page says.
* **B1 is answered as the brief asked**: S1 and S2 as predicted, one change at a time, the one that works named (the
  SDK the binary records); the two candidates struck through and retracted in place, the C6 cells, the verdict and the
  plain words corrected with a dated note; Android untouched.
* **m1 fixed, mutant redone.** One bit of `1-plain/jump.samples` flipped in a copy of the fix run's artifact: that visit
  fails, the other passes (killed); with the new digest line removed from `verdict.mjs` the same mutant passes (the
  check is what kills it). **n1**: Gradle 82 with its four files. **m2, m3**: owed in `docs/lines/native.md` to the
  second of PR 734 and PR 720 to merge.
* **Nothing outside the brief.** The diff touches the workflow (one step, the visits' app path, `out/*.txt` kept),
  `lab/compose-app/ios/` (`App.swift`'s screen record and `screen` kind, `build.sh`'s `vtool` line, the new `screen.sh`
  and `variants.sh`), `verdict.mjs`, the page, its rows and three lines of the line doc. No `client/`, `server/` or
  existing workflow; trigger, `contents: read`, no secret and pins as before.
* **On a scratch merge onto `claude/release-v0`** (`66bf78021`; the release is an ancestor of the branch): comment
  budget ok; line docs within 12 288 bytes (`native.md` 9 681); no personal path; `check_lab_absent.sh` OK; links: 4
  unresolved against the release's own 3 (m1 below).

## Blocker

None.

## Minor

* **m1. A new unresolved path.** `scripts/check_links.py` on the scratch merge: `PATH docs/lines/native.md:29:
  `lab/rn-app/core/`` — that directory is PR 720's, not in `claude/release-v0`. Named beside its branch or commit, as
  the checker accepts, it resolves. A wording minor (§Rules of this file): gathered, no fix row.
* **m2. "Why swiftc's link recorded 15.5: not found" — the run's own build log has a lead.** `build.log` in both iOS
  artifacts, line 8, before the link's `ld` warnings: `clang: warning: using sysroot for 'MacOSX' but targeting
  'iPhone' [-Wincompatible-sysroot]`. *Theory*, not measured here (no macOS in this container; the runner's macOS SDK
  version is not in the rows): some clang driver in the build took the macOS SDK as its sysroot, and 15.5 is Xcode
  16.4's macOS SDK version, so the link recorded the macOS SDK's version against an iOS-simulator target. If so the
  simpler fix is the link run with the iOS simulator SDK as its sysroot (`SDKROOT="$SDK"` or `xcrun --sdk
  iphonesimulator swiftc`), the cause rather than the header rewritten after it. What decides: the base copy's
  `vtool -show-build` with that one change and the `vtool` line removed. The measured fix stands either way (the screen
  equals the paint); the page could cite the warning beside "not found". Gathered, no fix row.
* **n1. Lines written** stay at `ca6375dbb`; the iOS build the trial keeps is now `build.sh` 35 (was 31, the `vtool`
  line) and `App.swift` 100 (was 81, of which the screen record is the lab's), plus `screen.sh` 31 and `variants.sh` 37
  of runner scripts. APP-TRIALS-COMPARED reads these counts.

## Not run

`scripts/gate.sh` whole: it stops at its prerequisites in this container (`client/transport/wasm/pkg` absent), as the
fix row's log shows; the steps above were run by hand on the scratch merge. Nothing was rebuilt or launched here: CI
built and ran both systems in both runs. The Android job's rows of the two runs were not read (unchanged, not counted).
The line doc on the branch still says "its fix review next": not this row's branch to push.

## Ends

ready to merge: `claude/app-trial-compose`, `91cd4ac4e`. Not merged (§Merges of the queue file it cites).
