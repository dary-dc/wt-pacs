# APP-TRIAL-COMPOSE-REVIEW: findings

Blind review (this session wrote none of the work) of PR 734, `claude/app-trial-compose` at `3d25f708c`, against its brief,
the row's `## Plan` and §Reviews of `docs/queue-measure-2026-12-22.md`. 2026-12-23.

## Held

* **The protocol came first.** `0b998fb82` (08:44:24 UTC) precedes the failed first run 51289726708 (08:44:29, no visit
  reached), the counted run 51293435174 at `0935f8345` (09:04:27) and the rerun 51298676926 at `ca6375dbb` (09:31:45).
  Lines 1–124 of the page are byte-identical from `0b998fb82` to `3d25f708c`; the rerun's changes were declared in the page
  before it ran.
* **The rows are the runs'.** The 30 committed files are byte-identical to the artifacts `compose-app-android` and
  `compose-app-ios` of both runs; every SHA-256 in the four `sums.txt` (72 lines) checks against the artifacts' `.rgba` and
  `.samples`.
* **The numbers recompute** (*measured*, `recompute.mjs` here: the product's WASM OpenJPH and XXH3 on the run's
  `dbts_a1.sbnd`, `client/paint/reference.js`): frames 0, 28 and 38 decode to their metadata digests; in all 12 visits
  (both runs, both systems) every kept `.samples` matches its digest and every kept paint equals `paintReference` on the
  decoded frame, 0 bytes differ. The screen: the counted run's Android crops 2 614 004 bytes differ (the dialog, as the page
  says); the rerun's 0, 4 of 4; iOS 2 310 696 bytes, max 183, in all 4 visits, as the page says.
* **Nothing outside the brief.** Against `claude/release-v0`: a new workflow, `lab/compose-app/`, two members in
  `lab/Cargo.toml`, `lab/Cargo.lock`, the page, its rows, three lines of `docs/lines/native.md`. No change to `client/`,
  `server/` or an existing workflow. `compose-app.yml`: push to its own branch only, `contents: read`, no secret, actions
  pinned by commit at `gate.yml`'s pins.
* **The React Native trial's B1 is not repeated**: on the branch merged onto `claude/release-v0` (scratch, `a48828073`),
  `dep_audit.lab_lock_follows_root()` returns nothing; the core pins `wgpu =30.0.1`, the root's.
* **On the scratch merge**: comment budget ok; line docs within 12 288 bytes (`native.md` 9 240); links: the same 3
  unresolved as `claude/release-v0` alone; no personal path; `check_lab_absent.sh` OK.
* **Line counts** (`wc -l`) as the page gives them, but Gradle (n1).

## Blocker

**B1. The iOS screen's cause: the page's two candidates do not fit the rows; the rows fit a cause in our build.** The page
(§Results, the rerun's C6 and the paragraph under it) says the screenshot shows the paint "resized by under 1 % after the
view", cause not found, and names two candidates, "the simulator's composition of a Metal layer … or Compose's placement of
the UIKit view"; the Result says "No fix row: … nothing of ours is known at fault". Both candidates act on the view alone.
The rows say otherwise (*derived*, `fit.py` here, mean |Δ| over a 900 × 900 box, same in all 4 iOS visits):

| geometry of the paint in the 1179 × 2556 screenshot | mean \|Δ\| |
| --- | --- |
| 960 × 960 at (0, 300), as the view reports | 4.336 |
| 967 × 965 at (0, 304), the page's best fit | 1.442 |
| the whole window drawn at 1170 × 2532 and scaled to 1179 × 2556 (960 × 1179/1170 = 967.4 wide, 960 × 2556/2532 = 969.1 high, from y 302.8) | **0.442** |

The fit three times closer is the whole app scaled by the screen's two ratios: 1170 × 2532 is the 390 × 844-point screen of
earlier iPhones at scale 3, 1179 × 2556 the simulator's iPhone 16 (393 × 852). So the app most likely runs in a
compatibility size and the system scales its whole window, Compose and the Metal view alike. *Theory*, not measured here:
the cause is the hand-linked `.app` (`ios/build.sh`: `swiftc` with `-target arm64-apple-ios15.1-simulator`, an
`Info.plist` without the keys Xcode writes), which the *RN* trial's Xcode-built app did not share — its `UIImageView` was
equal on the same runtime. If so the defect is ours and in reach, the C6 row and the plain-words "we have not found why" are
wrong, and the owner's question (a plain UIKit Metal view, simulator and an iPhone) is asked on the wrong candidates.
What decides, on the simulator in CI: the rows record `UIScreen.main.bounds`, `nativeBounds` and the window's size; at
390 × 844 points, the build fixed until they read 393 × 852, and the screen check repeated.

## Minor

* **m1. The verdict trusts the app's `exact` for the kept samples.** Mutants on the rerun's Android rows, `verdict.mjs`
  as committed: one byte of a kept paint → that visit fails (killed); one frame inexact in the fill → killed; the jump to
  frame 27 → killed; one bit of `jump.samples` → **passes** (the paint is compared with the reference on the app's own
  samples, whose digest only the app checked, and the flipped sample is not on the 960 × 960 view); the screenshot
  removed → `pass` unchanged by design (C6 is reported apart). Nothing in the results changes: `recompute.mjs` checks the
  samples' digests independently. *RN*'s verdict is the same file.
* **m2. A merge order to settle.** The branch and PR 720 (`claude/app-trial-react-native`) conflict on `lab/Cargo.toml`,
  `lab/Cargo.lock` and `docs/lines/native.md` (a scratch merge of both onto `claude/release-v0`); the second to merge
  regenerates the lock and re-runs `lab_lock_follows_root`.
* **m3. Two copies of the React Native trial's files** in `lab/`: `core/src/display.rs` (identical to
  `lab/rn-app/core/src/display.rs`) and `core/decoders.sh`. Simpler: one shared, once both trials are in.
* **n1.** "Gradle 80": `build.gradle.kts` 6, `settings.gradle.kts` 15, `app/build.gradle.kts` 57, `gradle.properties` 4,
  82 by `wc -l`.

## Not run

`scripts/gate.sh` (as the trial: it stops at its prerequisites, `client/transport/wasm/pkg` absent in this container; the
steps above were run by hand on the scratch merge). The lab crates were not rebuilt here: CI built them for both systems in
both runs.

## Ends

Not merged. B1 appends APP-TRIAL-COMPOSE-FIX and its review; m1–m3 and n1 go with it as a clause each.
