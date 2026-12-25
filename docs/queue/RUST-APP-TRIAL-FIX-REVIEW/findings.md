# RUST-APP-TRIAL-FIX-REVIEW: findings

Blind review (this session wrote none of the trial or its fix) of `claude/rust-app-trial` at `50b7ed665` (draft PR 901
into `claude/release-v0`), the fix of `24ee286bb` by `docs/queue/RUST-APP-TRIAL-REVIEW/findings.md`, against the
RUST-APP-TRIAL-FIX brief, §Reviews and `docs/native/evidence/rust-app.md`. 2026-12-25.

Fixtures: the artifacts of GitHub Actions run 51817083202's second attempt (`rust-app-android` 17869034859,
`rust-app-ios` 17869149575, `demo-series` 17870035921, on `61b7d89f9`) and of the fix's run 51843867629 (on `4d2af95a2`:
17872295731, 17872236681, 17871242491); series `dbts_a1`, 56 frames of 1142 × 1785, 12 bits; one Android emulator
(SwiftShader) and one iOS simulator. Behaviour only: no time here is a phone's. The lavapipe arm ran in this container
(llvmpipe, Mesa 25.2.8, LLVM 20.1.2), installed for that arm only.

## What was rerun

| claim | how | result |
| --- | --- | --- |
| B1: the lab lock follows the root | `scripts/dep_audit.py`'s `lab_lock_follows_root()` called directly on each commit | **0** entries on `50b7ed665`, **47** on `24ee286bb`, 0 on the merged release `9c7399ff8` (*measured*) |
| B1: the shared lab files are the release's | `git diff` of `lab/Cargo.toml`, `lab/Cargo.lock` against `9c7399ff8` and `f238db911` | empty both |
| B1: the trial's build is unchanged | packages of `lab/rust-app/Cargo.lock` against `24ee286bb`'s `lab/Cargo.lock` | 631 packages, **0** not in the old lock (88 of the old not needed): the same crate versions the counted run built |
| B1: the builds find their output | `lab/.cargo/config.toml`'s `target-dir = "../target"` applies under `lab/rust-app` | the paths `ios/build.sh` and the workflow copy from hold; run 51843867629 built both apps |
| M3 on attempt 2's rows | `verdict.mjs` of each commit on attempt 2's artifacts, `visit.json` rebuilt from its metadata | `50b7ed665`: Android exit 1, plain's drag `{i: 1, at: 28}` fails (deaf 1, alter 0); iOS exit 0, drag 35 holds. `24ee286bb`: Android exit 0, plain's drag **holds**. So attempt 2's rows fail the new check and passed the old |
| M3 mutated | four mutants of `verdict.mjs`, run on attempt 2's Android rows | `drag.i > 0` restored, `slackFrames` 3 → 27, the swipe's release 0.5 → 0.02, `Math.abs` dropped: each makes the broken drag pass (4 of 4 caught by those rows); unmutated, it fails |
| fit: the verdict rows | `verdict.mjs` at `50b7ed665` on run 51843867629's artifacts | both `verdict.jsonl` equal the committed and the artifact's (sorted keys); fit worst 2 (1080), 4 (586), 1 (iOS 1179), screens equal; every committed file `cmp`-equal to the artifact; `sums.txt` holds on both |
| fit: the lavapipe arm | `client/native`'s `paint-check` (release build) on the committed `cells.json`, pointed at the artifacts' samples, Vulkan on lavapipe; then the committed `compare.mjs` | the three RGBA **byte-equal** to the committed `lavapipe/sums.txt`; `compare.txt` reproduced exactly: lavapipe worst 1 at all three sizes (393, 129, 318 bytes), app worst 2, 4, 1 |
| the page's new numbers | from the sizes and the rows | crop 1080² / (1142 × 1785) = 57.2 %, 586² = 16.8 %; drag target round(0.5 × 55) = 28, iOS round(0.6 × 55) = 33, landed 35; Rust 462 with `build.rs` (3), Cargo 24 at `61b7d89f9`; iOS 19 556 KiB = 20.0 MB; M2's times as the previous review measured |
| nothing else changed | every non-merge commit `24ee286bb..50b7ed665` and the merge's `--remerge-diff` | only `lab/rust-app/` (own workspace; the fit visit, a `fit` word in `lib.rs` that only the new visit sets), four lines of `.github/workflows/rust-app.yml` (the build's directory), `LAB_LOCKS`, `lab/Cargo.{toml,lock}` back to the release's, the page, its rows, `docs/lines/native.md`; the merge resolved `macos_build.py` to the release's and the line doc |
| gate | `scripts/gate.sh --parts lab,native --brief` on `50b7ed665` | run 1 failed in `cargo test -p series-server --features lab-levers` on one test's port (`Address already in use` on the WebSocket's TCP listener; the test passes 3 of 3 alone; not this change: SERVER-TEST-PORT-PAIR appended); run 2 **GATE OK** in 140 s, four steps skipped by name (logs: `gate.log`, `gate-2.log` here). The product part not run here. CI did not run on PR 901 at `50b7ed665` (no check run: the PR conflicts, m1) |

## Seen outside the change

The release's server test above fails when another socket holds the TCP port with the number QUIC was given (*theory*
from the message). Its fix row and review, SERVER-TEST-PORT-PAIR, are appended to the queue file.

## Blockers

None. B1, M1, M2 and M3 are closed as the findings asked, and m1, m2, m5, m6 are on the page; m3 was done then and has
drifted since (m1 below).

## Minor (gathered, no fix row of their own)

* m1. **PR 901 conflicts with the release again.** The fix merged `claude/release-v0` at `9c7399ff8`, but PR 892 had
  moved it to `f238db911` at 20:27:58, before that merge; GitHub marks the PR `dirty`, so CI's gate did not run on
  it. A scratch merge onto `f238db911` conflicts in `docs/lines/native.md` (the merged file 14 000 bytes with markers,
  over the 12 288 limit) and one line of `docs/native/design.md` (§Open 1's evidence: the release's Tauri sentence and
  the branch's Rust sentence, both to keep). Docs only: whoever merges re-merges, keeps both sentences and trims the
  line doc.
* m2. M3's target is `release[touch] × (n − 1)`, a copy of where `android/run.sh`'s swipe and `src/lib.rs`'s own drag
  let go (0.5, 0.6), not read from the layout as the brief asked. Equal here (the swipe ends at the slider's middle,
  x 540 of 42–1038), and the comment names both sources; iOS lands 2 frames off its 0.6 (35 against 33), inside the
  3-frame slack. A change to either gesture must change the table too.
* m3. The lavapipe arm's three RGBA are kept only as their sums; they are reproducible (above) from the committed
  `cells.json`, the artifacts and `paint-check`, but the page should say the arm's command (`paint-check` with
  `VK_ICD_FILENAMES` set to lavapipe's) for a reader to repeat it.

## Verdict

ready to merge: claude/rust-app-trial, 50b7ed665 — after the re-merge of `claude/release-v0` m1 asks (docs-only
conflicts), with the gate green on the merged tree and CI's gate read on the PR. This row merges nothing.

## For the owner, in plain words

The fix to the all-Rust app trial does what the review asked. The app's extra libraries now sit in a list of their
own, so the list every lab tool shares is the release's again; I checked that the repository's rule passes now and
failed before, and that the app was built with exactly the same library versions as in the trial. The drag test now
asks that the slider lands near where the finger let go: the second run, which the old test wrongly passed, now fails
it, and four deliberate breakings of the test were each caught. The fitted picture is 2 to 4 shades off on the Android
emulator; I repeated the comparison on a software GPU and got the same, within one shade, so the extra comes from the
emulator's graphics, not from our painter. Nothing else in the trial changed. One small thing remains: the release
moved on while the fix was being done, so the branch must be brought up to date (two documents) before it can be merged.
