# REACT-NATIVE-SHELL-TRIAL-REVIEW: findings

Blind review, 2026-12-27, of REACT-NATIVE-SHELL-TRIAL: `claude/shell-react-native` at `748d85404` (PR 1006), against its
brief, its plan (in `docs/queue/REACT-NATIVE-SHELL-TRIAL.md`) and §Reviews. The commits after it (`545780eb1`..`15e792c82`)
are REACT-NATIVE-SHELL-TRIAL-FIX's and were reviewed by its own review; they are read here only where they touch these claims.
The reviewer wrote none of the work.

## Checked, and holding

* **Theory before the run.** Protocol `3ef0df47c` (§6 corrected, §Trial's protocol) committed 18:10:55 UTC, pushed with
  `646328f10`; the first counted run 51987803708 was created at 18:11:18 UTC on `646328f10`. No earlier run on the branch.
  Runs 51991751345 (`b83920a3f`) and 51997414594 (`16d37cba2`) each ran at a pushed commit whose change the page names.
* **Rows are the artifacts.** The 17 committed files under `docs/app/evidence/shell-react-native/run-*` are byte-equal
  to the runs' artifacts, downloaded 2026-12-27 (`shell-react-native-android`, `shell-react-native-ios`, all three runs).
* **Recomputed** (*measured*, by [`recount.py`](recount.py) on those artifacts; Android API 36 emulator, iOS 18.6
  simulator, GitHub's runners, demo set `dbts_a1`, 56 frames; behaviour only): `fill` and `cine` received 56, exact 56,
  inexact 0, unchecked 0, no error, in every visit: Android 12 per arm (3 runs × 2 rounds × 2 visits), iOS 8 per arm.
  The read-backs' SHA-256 are the same in both arms at each frame and size. iOS sizes: 1179×1998 in every read-back but
  the four of one React Native visit (run 51991751345), 1179×2277: as the page says. The first run's iOS `return` rows
  are split over two lines by a second `[]` (`b83920a3f` fixed it), as the page says.
* **The QUIC client is in the app's process, both systems** (the brief's first point). Android: during `return`, exactly
  one UDP socket whose inode is among `/proc/<app pid>/fd`, its uid the app's, in 12 of 12 visits (both arms); bound to
  0.0.0.0 and unconnected, as quinn's is; none after the app stopped, 12 of 12, while the same read lists 15 sockets of
  other uids each time (so the read discriminates). iOS: `lsof` on the app's executable finds one UDP socket, held by
  `Shell` (React Native) or `PageWhole` (plain), none after stop, 8 of 8; in each React Native visit the relay's log lines
  carry the same pid as the socket's owner (`Shell[28460]`, `[42291]`, `[35640]`, `[50750]`). The workflow builds the relay
  only as the apps' libraries (`cdylib` for x86_64-linux-android, `staticlib` for aarch64-apple-ios-sim); the host runs
  `series-server` alone.
* **Code.** Nothing outside the brief changed (`lab/shells/react-native`, the new workflow, `docs/app`, the line doc).
  `OurPage.kt` is the plain activity's set-up and nothing more; the iOS `OurPage` likewise. No simpler form found.
* **Its own question's sources**, re-fetched from the library's `master` 2026-12-27: "a subclass of `RNCWebViewManager`,
  `RNCWebView`, and `RNCWebViewClient`" (`docs/Custom-Android.md`) and "has not been adapted to React Native WebView yet"
  (`docs/Custom-iOS.md`), both verbatim.

## Blocker

**B1. Android's paint is not equal to the decode, in either arm; the page and the Result say it passed.** The brief asks
"painted equal to decoded", and §Trial's `fill` row is "the paint read back against the decode". Every Android read-back
(96: 4 per `fill` or `cine` visit, 24 visits, 3 runs, both arms) has `worst` 1: the largest per-channel difference from
the CPU reference paint of `lab/viewer/check-view.js` 76–98 is one level. The viewer's own check counts that a failure:
"frame … at zoom 1 differs from the CPU reference" when `b.worst !== 0` (`client/viewer/check.mjs` 557 at `956fa267d`).
iOS: `worst` 0 in all 64. The Android cells say only "the four read-backs' SHA-256 the same in both arms"; the Result says
"fill 56 of 56 exact with read-backs equal"; the plain words "every image exact". By the protocol's own outcome ("a check
that fails in both → the plain shell's defect, not React Native's") the viability verdict stands; the claim does not.
Renderer in every Android row: "Android Emulator OpenGL ES Translator (Google SwiftShader)". The same `worst` 1 is in the
plain shell's counted rows (`lab/page-whole/rows/counted-51905674466/app.jsonl`, 36 of 36) and in the browser arm of
`docs/app/evidence/client-cost-emulated/dry-run-51681425642-50d3fc189/dbts_a1/1-browser/visit.json`, unreported in both
pages; Compose's native paint there is `worst` 0.
Fix rows appended: REACT-NATIVE-SHELL-TRIAL-FIX-2 (the claim corrected in place) and ANDROID-PAINT-ONE-LEVEL-CAUSE (why
the page's paint in Android's WebView differs by one level), each with its review.

## Minors (no fix row)

* **m1.** The row's plan step 5, "a mutant (relay not started natively) must fail the socket-owner row", was not run, and
  the page does not say it was dropped. The stopped-app control, the other uids' sockets read as not the app's, and on
  iOS the relay's pid equal to the socket owner's stand in for it (above); the gap is in the record, not in the claim.
* **m2.** The branch tip's last workflow run, 52020024786 at `15e792c82` (after REACT-NATIVE-SHELL-TRIAL-FIX-REVIEW
  ended), is red: its iOS job's third visit could not launch the plain app just installed ("Application
  \"net.wtpacs.pagewhole\" is unknown to FrontBoard"), after two visits that ran. The same seeded order passed in run
  51991751345; the change since is a note line and `ROUND_VISITS`. Read as the simulator's install-then-launch race
  (*not confirmed*). FIX-2's push is docs only and starts no run (the workflow ignores `docs/**`), so its brief re-runs
  that failed job once.
