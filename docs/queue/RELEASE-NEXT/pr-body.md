The next release, one branch (Amendment 14): `claude/release-next`, from `main` `cf8e0176a`. Not to merge without the owner's word by this PR's number. RELEASE-NEXT-REVIEW reads it whole first; FINGER-SCROLL and NOISE-AND-QUALITY are merged into this branch by their reviewers.

## What is in it

One line a part, in the order merged (`--no-ff`, the branches themselves), with its review:

| part | what it does | reviewed |
| --- | --- | --- |
| `claude/list-one-row` `400779f46` | `/` lists one row a study; its AV1 views and deliveries are links; a view folds into its exact series' row only where the viewer accepts the pair | LIST-ONE-ROW-FIX-REVIEW: no blocker |
| `claude/memory-churn` `32835e8bd` | decoded frames reach the page as transferred buffers, not shared memory, so a cine no longer piles frames up past the memory window | MEMORY-CHURN-CLOUD-FIX-REVIEW: no blocker |
| `claude/visit-report` `d67b257dc` (draft 483) | off unless the host sets `VISIT_REPORTS=1`: then the page asks once whether to send a report of the visit when leaving; nginx keeps it, bounded; a button saves the report either way | VISIT-REPORT-FIX-REVIEW: no blocker |
| `claude/window-strip` `2a2e071cf` (draft 481) | `?strip=1`, off by default: a thin line under the picture, a cell a frame (ready, on this device, on the way, not asked), and four counts in the bar | WINDOW-STRIP-FIX-REVIEW: no blocker |
| `claude/lossless-stays` `78dd35abe` (draft 484) | a slice asked lossless once stays lossless for the rest of the viewing; no button back to the view (Amendment 13) | LOSSLESS-STAYS-REVIEW: no blocker |
| `claude/fixtures-at-a-glance` `cc0e14c61` | `docs/studies.md`: every study used, in plain words, with links | FIXTURES-GLANCE-REVIEW: no blocker |
| `claude/fixtures-philips` `f09a13685` | `lab/ingest-conformance`: nine public MR sets through both ingests against a second reader | FIXTURES-PHILIPS-REVIEW: no blocker |
| `claude/pr450-review` `ac6302cb3` (draft 482) | `docs/reviews/pr-450.md`: PR 450 read before its merge | PR-450-READ-REVIEW: no blocker |

Two commits of this row on top:

* `client/viewer/check.mjs`: the strip's phone check waits until the line is above the bar before it measures (WINDOW-STRIP-FIX-REVIEW M1: it failed 3 of 11 runs on correct code). The check only; no product change.
* `client/viewer/index.html`: on a phone with the strip on, the report button stays on screen (below). A layout rule; nothing on a frame's path, so not timed.

The merge conflicts and how they were settled: `docs/lines/client.md` and `docs/lines/release.md`, both entries kept; `client/viewer/index.html`, the strip's line and counts beside the report's ask and button; `deploy/web-files.sh`, both `strip.js` and `visit-report.js`; `client/viewer/viewer.js`, the Lossless press counted for the report and always asking the exact frame (the visit report's branch still had the press toggle back to the view, which Amendment 13 removed).

## What each part does to another, and how it was tried

All on the deploy image built from this branch (`docker compose -f deploy/compose.yml build`, `EVERY_SERIES=1`), opened in headless Chromium by `claude/work-ledger:docs/queue/RELEASE-NEXT/together.mjs`, on a desktop's width and an emulated Pixel 7:

* **The list and the rest.** From `/` the study row's link opens the view; the strip and the metrics are off, the way back is shown. The list's links carry no `?strip=1`: the strip is turned on by the address alone, as its row intends. Going back to the list is a page hide, so a report is sent then when the user chose to: *measured*, the host's log gained the report.
* **The lossless slice and the visit report.** The one code conflict. The report counts one press per press; the saved report said `losslessPresses: 1` after one.
* **The lossless slice and the strip.** Slice 0 asked lossless, then 40 slices away and back, at 120 ms a step and with no wait: by the view worker's own paint events it was painted three more times, each time lossless; the view's label never came back. The strip kept drawing throughout. Its cells show the view's state, not the exact frame's (the strip's known limit).
* **The lossless slice and memory.** The exact frame takes the view frame's place in the same store, so memory is bounded as before (LOSSLESS-STAYS-REVIEW, unit level); not read in a browser with a slice asked.
* **The strip and the visit report.** Both live in the bottom bar. **Found**: on a phone with the strip on, the folded bar pushed the report button off screen (its right edge at 637 px of 412; with the strip off it fit). **Fixed**: the status line gives up its room first, then the counts, which are cut short folded; a tap still shows them in full. After: the button ends at 404 of 412, unfolded too; the desktop bar is unchanged to the pixel.
* **Transferred frames and the rest.** The strip reads indexes, never pixels; the report reads counts. Memory with a cine on the largest series, *measured* (`lab/viewer/memory-churn.mjs`, renderer PSS, 2 rounds of a 90 s cine, a fresh browser a load): `dbts_b1` single frames peak 772 and 766 MiB (the memory branch measured 717–779 transferred, 2 266–2 367 shared); groups of 8 peak 1 117 MiB both rounds (the shared frames' 90 s rows, before the fix: 7.8–9.7 GiB).
* **The fixtures' documents and the review of PR 450**: documents only, nothing they touch is code.

Defaults, each as each part had it alone: *measured* on the image, without `VISIT_REPORTS`, `GET /visit-report` answers 404 and no ask is shown; with it, 204 and the ask once after the first picture. The strip is off without `?strip=1`. On the DBT series and on the ultrasound clip (`usb_cine-q8-g8`), every claim of `together.mjs` held but one: the console shows a 404 on every visit to a host without reports. That is the page's one `GET /visit-report` asking whether reports are kept; the answer is meant, but it reads as an error to anyone who opens the console.

## Measured

* `scripts/gate.sh` whole on `c2176f34b` (the merges and the check's repair): **GATE OK in 443 s**; skipped by name: the native painter and window checks (no Mesa lavapipe or Xvfb), the stacks end to end (`usb_cine_rgb` and `dbts_a1` not fetched), the viewer's cross-codec arm and Firefox.
* `scripts/gate.sh --quick` on `db1802116` (with the bar's rule): **GATE OK in 318 s**, the same skips and the rebuild's.
* The deploy image built (`REGISTRY=mirror.gcr.io/library`, the same pinned digests, since Docker Hub answered this host 429) and served `dbts_b1` and `usb_cine`: the list, one study opened, each check above. In the sandbox it starts with `MEMLOCK=8388608 NOFILE=20000`, as `deploy/README.md` names for a host with those limits.

Fixtures and limits: `dbts_b1` (50 slices, 2560×3328, 10-bit) and `usb_cine` (64 frames, 512×512, 8-bit) from `scripts/demo-series.sh` at Q 8; one 4-core cloud container, loopback only, headless Chromium on SwiftShader; a phone only emulated (Pixel 7's width and touch, not its processor or memory); no real link and no loss. Nothing is timed against `main` here: each part was timed by its own row, and this row added no code on a frame's path.

## Known and left

* LOSSLESS-STAYS-REVIEW M1: exact frames are asked one at a time, so a far slice's ask in flight holds back the one under the hand; where the exact bytes must come over the network, the cost page's bound (decode only) underestimates the wait.
* LOSSLESS-STAYS-REVIEW M2: when the exact connection is lost just as a dropped exact slice is needed again, that slice falls back to the view with the red "check failed" label until the reader presses again.
* The visit report's minors (VISIT-REPORT-FIX-REVIEW N5–N9) and the strip's N1 (unfolded on a desktop the counts take a whole row) stand as their reviews left them.
* The 404 in the console on a host without reports, above.
* `lab/phone/runner.test.mjs` fails one of 11 on this branch and on `main` alike (not in the gate).

Drafts 481, 483 and 484 stay open, each with a line pointing here.

## In plain words

Everything reviewed since PR 450 is now on one branch, so it can be checked together and merged with one word. The pieces mostly do not touch: the list only opens pages, the documents are documents, and the memory fix changes how a picture travels inside the browser, not what anyone sees. Where they do touch, I tried each pair on the real deploy image with real breast studies. Pressing lossless is counted in the visit report, and a slice you made lossless stayed lossless however I scrolled away and back. One real clash: on a phone with the live strip turned on, the strip's counts pushed the report button off the edge of the screen. I fixed it with one rule, so the status text and then the counts give up their space first. Memory during a long cine stays under 1.2 GB on the largest series, where it used to climb to several GB. Two limits of the lossless change, and a harmless 404 in the console on hosts that do not collect reports, are listed above for you to decide on.
