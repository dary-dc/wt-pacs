# RUST-APP-TRIAL-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/rust-app-trial` at `24ee286bb` (draft PR 901 into
`claude/release-v0`), against the row's brief, §Reviews and the evidence page `docs/native/evidence/rust-app.md`.
2026-12-25. Fixtures: the counted run's own artifacts (GitHub Actions run 51817083202 attempt 1, `rust-app-android`,
`rust-app-ios`, `demo-series`: `dbts_a1`, 56 frames of 1142 × 1785, 12 bits), a second attempt of the same run on the
same commit, and this container (Linux, Node 22, no Android SDK, no cargo-audit, no WASM build). Behaviour only: no
time here is a phone's.

## What was rerun

| check | how | result |
| --- | --- | --- |
| protocol before the counted run | commit times against the run's `created_at` | `f1ed349a7` 15:03:07 and `d6e225ea5` 16:26:39 before run 51817083202 (16:48:38); `53c8edd2c` (the tap step, the network step's place) 16:48:45, **7 s after** (M2) |
| the verdicts from the rows | `lab/rust-app/verdict.mjs` on the downloaded artifacts, `visit.json` rebuilt from the demo's metadata as `lab/compose-app/serve.sh` writes it | both `verdict.jsonl` reproduced exactly (sorted-key comparison); exit 1 on Android (plain's drag), 0 on iOS |
| the committed rows are the run's | `cmp` of every `rows.json`, `steps.log`, `verdict.jsonl`, `sums.txt`, `size.txt`, `device.txt` against the artifact; `sha256sum -c` of `sums.txt` against the paints | all equal; all sums hold |
| §Results' numbers | from the rows | 56 of 56 frames exact; Android tap → frame 41 (shown "Frame 42 of 56") in all three visits, one `moved` row (0) at the swipe's press and none after; iOS own events → 6 then 35; re-dials 30 and 35 ms after each word (plain 7061→7091, 31343→31378 ms; alter 30, 30); rotation 2400 × 1080, side 586; *deaf* two words, no re-dial — all as the page says |
| mutants of the verdict (data broken on purpose, copies of the counted rows) | a paint byte flipped (iOS return; Android rotate), one screenshot pixel flipped inside the square (iOS return: `worst 1, count 1, row 500`), the network re-dials removed, one fill frame `exact: false`, the iOS drag's `moved` rows removed, the *alter* visit given unaltered samples | 7 of 7 caught (the last: exit 1, `caught: false`) |
| lines by language | non-empty lines of `git ls-files lab/rust-app` | Rust 459 in `src/` (237, 146, 37, 29, 10), Slint 51, Java 14, manifest 17, plist 33, shell 38, runner and verdict 285: as the page; plus `build.rs` 3 lines of Rust, which the page counts in "27 of Cargo" (m2) |
| the toolkit's Java | `i-slint-backend-android-activity` 1.19.1 from crates.io | `java/SlintAndroidJavaHelper.java` 679 non-empty lines, as the page |
| sizes | `size.txt` of the run | APK 12 096 092 B, `librust_app.so` 24 309 576 B, `libdecode.so` 3 860 680 B: as the page; iOS `du -k` 19 556 (m1) |
| the claims rerun | attempt 2 of run 51817083202, same commit `61b7d89f9` | see §Attempt 2 |

## Blocker

**B1. The gate goes red on `lab/Cargo.lock`.** Adding `rust-app` to the lab workspace puts 47 packages in
`lab/Cargo.lock` at versions `Cargo.lock` lacks, four of them crates other lab crates already used, bumped (`arrayvec`
0.7.8 → 0.7.9, `regex-automata` 0.4.18 → 0.4.19, `regex-syntax` 0.8.11 → 0.8.12, `smallvec` 1.16.0 → 1.16.7), and 280
new package names. `scripts/dep_audit.py`'s `lab_lock_follows_root()` (the gate's step "lab/Cargo.lock names no crate at
a version Cargo.lock lacks") returns 47 entries on the branch and 0 on `claude/release-v0`'s tip and on the merge base
(*measured*, the function called directly: this container has no cargo-audit, so its gate skips the step by name, as the
trial's own gate run did; CI's gate installs cargo-audit, `gate.yml` lines 114–120, and would fail). *Simplest form:*
`lab/rust-app` its own workspace with its own lock, as `lab/other-clients/h3` is, named in `dep_audit.py`'s `LAB_LOCKS`;
`lab/Cargo.lock` and `lab/Cargo.toml` back to `claude/release-v0`'s. It removes 280 packages from the lock every lab crate
shares and the four bumps.

## Major

**M1. "Paints the series exact" holds for a crop, and the fitted paint was off its bound.** The amendment before the
counted run (`d6e225ea5`) paints the frame 1:1 and centred in the square. The frame is 1142 × 1785, so the reader sees
1080 × 1080 of it in portrait (57 % of the frame's area: 95 % of its width, 61 % of its height) and 586 × 586 after the
rotation (17 %), with no fit, zoom or pan to reach the rest (the screenshots of `plain/tap` and `plain/rotate`). The page
says "1:1 ... centred" but not what the reader loses, and its verdict and plain-words section say "showed every image of
the test series exactly", which a reader takes for the whole picture. The fitted paint it replaced was off the reference
by up to 2 codes at 1080 and 4 at 586 on the Android emulator, 1 on iOS (try 51810944632's rows: `worst` 2, 2, 4 and 1),
where `docs/native/README.md` holds the fitted paint to "within 1 code, the bound it is held to, as M1 measured" (on
lavapipe). Whether that is SwiftShader's sampling or the painter's, it is the picture a reader would get, and the page
gives it as "a paint fitted to the square differed ... by up to 4 codes" without the bound or a cause. Not a toolkit
cause (the same painter as the Compose trial), so the route's verdict stands; its scope does not.

**M2. An amendment after the counted run started, and earlier runs relabelled.** `53c8edd2c` (the tap step "added
before the counted run", the network step "amended before the counted run") was pushed 7 s after run 51817083202 was
created; the code it describes (`b992b88af`, 16:48:25) and the verdict's change (`61b7d89f9`: return and rotate compare
with the tap's frame) were pushed before. The row's own Resume (15:34) named "the first run after f1ed349a7 that can
paint" as counted; runs 51810944632 and 51814362598 both painted after it and became tries. Both are reported with their
verdicts committed, and nothing they show is better than the counted run (Android's drag reached frame 1 or 2 there, 0
here), so no result is hidden; the page should say the counting rule moved, and when.

## Minor (gathered, no fix row of their own)

* m1. iOS size: `du -k` gives 19 556 KiB of disk use, which is 20.0 MB or 19.1 MiB, not "19.6 MB"; a file size
  (`stat`) is what the Android sizes are.
* m2. `build.rs` (3 lines of Rust) is counted as "27 of Cargo"; Rust is 462 with it.
* m3. Merged onto `claude/release-v0` (`9c7399ff8`) in a scratch tree: two conflicts, `lab/safari-session/macos_build.py`
  (the release already holds the same change, as `SRC`) and `docs/lines/native.md`'s first line; resolved, the line doc
  is 12 694 bytes, over the gate's 12 288.
* m4. `src/viewer.rs` is a 146-line copy of `lab/compose-app/core/src/lib.rs`'s holder without its bindings; two
  copies to keep true while both trials live (no change asked: both are lab, and a shared crate would be built for two).
* m5. The slider's track right of the handle is drawn black on the black window (every pixel `(0, 0, 0)` from the handle
  to the end, both systems): the reader cannot see where the slider ends.

## What a reader would miss first in the screens shown

The whole image. Every screen shows a centred 1:1 crop of a 1142 × 1785 frame: in portrait the top and bottom 20 % are
off the screen, after the rotation five sixths of the frame, with nothing to fit, zoom or pan. Next, the slider's extent
(m5): only the part left of the handle is drawn, so where one is in the series is read from the label alone. After
those, what the shipped viewer has and this window lacks: contrast (window centre and width), the series' name and the
patient's, and a way to another series.

## Attempt 2

(below, when read)

## Verdict

(below)
