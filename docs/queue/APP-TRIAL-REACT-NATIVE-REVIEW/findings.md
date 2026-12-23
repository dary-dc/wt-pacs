# APP-TRIAL-REACT-NATIVE-REVIEW: findings on PR 720, `claude/app-trial-react-native` at `e6a551666`

Blind (by `ZeNrDAGE`; APP-TRIAL-REACT-NATIVE was `13fSgzSa`), 2026-12-23, by §Reviews of `docs/queue-measure-2026-12-22.md`.

## What was checked, and held

* **Page before the run.** Protocol at `2792a1fab` (05:19:29 UTC); counted run 51266081279 at `c005a4c5b`, created
  06:28:17, success, three jobs green. `git diff 2792a1fab e6a551666` on the page touches only §Results (the protocol,
  predictions R1–R6, copies and threads unchanged); the deviations (fill asked after the first change, the view 300 px
  down, screen once) are disclosed there as made before the counted run.
* **Rows are what the page says.** The 11 committed files under `run-51266081279-c005a4c5b/` are byte-identical to the
  run's artifacts `rn-app-android` and `rn-app-ios` (downloaded by `gh api`, `cmp`). Every visit: `pass` true, first,
  jump, scroll and screen `worst 0, count 0`, `seen.exact` 56, `errors` and `ended` empty; the change visits hold 3 dials
  (open, network, network) and 2 `network: changed` events, as written.
* **Recomputed, independently** (*measured*, scratch tools beside this file, not on the branch). From the run's
  `demo-series` artifact (`dbts_a1.sbnd`) and the product's own WASM decoder (`client/decode/htj2k.js` over
  `wasm/built/openjph`, under Node): frames 0, 28 and 38 decode to their metadata digests (`4619fc69eebb8b93`,
  `c681a337a7567d2c`, `28005d838294ddb2`); `paintReference` of frame 38 with the display each visit's rows kept equals
  the screenshot's 960×960 crop at (0, 300), **0 of 3 686 400 bytes differ**, on Android 1-plain and 1-change and iOS
  1-plain. The six visits' crops are one image (SHA-1 `7796d50416d1`), on both systems.
* **Mutants of the verdict, redone** (its `.rgba`/`.samples` rebuilt from the decoder and the reference, then broken):
  one byte of `scroll.rgba` (scroll and screen fail, `pass` false); one byte of `first.rgba` (first fails); frame 28's
  samples as frame 0's (first fails, 2 552 958 bytes); frame 28's `voi.width` + 1 in the rows (jump fails, 15 360);
  one screenshot pixel (screen's check fails; `pass` does not take the screen, R6 is reported from it apart). 5 of 5 killed.
* **Nothing outside the brief changed.** `git diff` against `claude/release-v0` is empty for `client/`, `server/`,
  `ingest/`, `common/` and every existing workflow; the new `rn-app.yml` runs on a push to its own branch only,
  `permissions: contents: read`, no secret, actions pinned by commit as `gate.yml` pins them.
* **The JavaScript claim.** `controller.js` 531, `store.js` 130, `clock.js` 85, `depth-cut.js` 6 = 752 lines at the tip,
  imported by path, untouched; `downloader.js` 963 + `consumer.js` 267 + `cache.js` 119 = 1 349 not run, as written;
  the two globals are detected at run time (`missing` in every row).
* **On the branch merged onto `claude/release-v0`** (scratch tree, merge `9e35a2026`): comment budget ok; line docs
  within 12 288 bytes; `check_personal_paths.sh` no personal path; `check_links.py` 3 unresolved, as on the base.
  `scripts/gate.sh` itself does not run in this container (the WASM client's build is missing at its prerequisites).
* **Simpler form.** None found that keeps the brief: one Rust module over `client/native` unchanged, a hand-written
  binding with no frame crossing it, and `display.rs` copied (47 lines) rather than moved into the product.

## Blocker

* **B1. The gate's dependency step fails on the merged tree: `lab/Cargo.lock` names 26 crates at versions `Cargo.lock`
  lacks.** `scripts/dep_audit.py`'s `lab_lock_follows_root()`, run on `9e35a2026`, returns 26 (0 on `claude/release-v0`):
  among them `wgpu`, `wgpu-core`, `wgpu-hal`, `wgpu-types`, `naga` 30.0.2 (root 30.0.1), `indexmap` 2.15.0 (root 2.14.2),
  `jni` 0.21.1 (root 0.22.4), and `windows-sys` 0.45.0 with its targets; `main()` exits 1 on any (`DRIFT lab/Cargo.lock:`),
  and `gate.yml` runs it on every push to `claude/release-*` with `cargo-audit` installed. The worker did not run the gate
  (status file). It also qualifies a claim: the app's painter is `client/native`'s source unchanged but built against
  wgpu and naga 30.0.2, not the product's 30.0.1. Fix: the lab lock brought to the root's versions
  (`cargo update --precise`), `jni` at 0.22.4 with `android.rs` adapted, and the run repeated at the fixed commit.

## Majors

* **M1. The second change carries nothing; the page says it does.** After Wi-Fi returns (`network: changed` at +25.6 s,
  dial 2 ok) no frame is asked: the fill ended at +3.5–4.3 s and the jump and scroll paint from the Rust store
  (`decode: n`, `keepMs: 0`). "one re-dial per change … no frame lost, fill and steps after it exact" (R5) and "each time
  the app reconnected by itself and nothing was lost" (plain words) hold for the first change; for the second only the
  dial is shown. Say so in place, or ask a frame on the second session (an emptied store) in the repeated run.

## Minors

* **m1. "No change fell inside a fill" understates visit 1.** The controller's fill runs from the open (`fillMs`
  3 546 / 4 208), so the change is inside it; in 1-change the 55 asks went out at +1.77 s, after the system's word
  (+1.65 s) and before the new session (+2.66 s), so they were owed across the re-dial and served by the new session's
  want; in 2-change they followed it (+1.80 s after +1.64 s). Rust records nothing per session, so which session carried
  which frame is not in the rows. Name it per visit.
* **m2. `decodeThread: "net"` is not the decoder's thread.** It is the thread of `collect` (`lib.rs:153`), which takes
  decoded frames; `client/native`'s decoder thread is unnamed to the rows. The page's thread paragraph is right from the
  code; the field's name says otherwise. Rename it (`collectThread`) or drop it.
* **m3. The paints of frames 0 and 28 cannot be recomputed from the rows.** `.rgba` and `.samples` are not uploaded;
  only frame 38's chain is recomputable (through the screenshot, done above). Upload them, or their SHA-256, in the
  repeated run.
* **m4. Not every version is pinned.** Xcode is the runner's default (16.4 recorded, not chosen), the Android
  `emulator` package is the latest, and no `Podfile.lock` is committed.

## Nits

* n1. Line counts at the tip: `App.js` 149 (page 147); scripts and verdict 253 (page 250); Kotlin's 153 leave out
  `MainActivity.kt` and `MainApplication.kt` (48) and the workflow's 199 lines are not counted: say which.
* n2. `App.js`'s comment "so the fill crosses it" contradicts the page (m1).
* n3. Each job's verdict step ends `|| true`: the run is green whatever the visits; harmless for a read run, but say it.

Ends: not merged (the row's table line); B1 appends APP-TRIAL-REACT-NATIVE-FIX and its review.
