**Release 2026-12-03** (Amendment 15: a release is named by its date). `claude/release-2026-12-03` was created from `claude/release-next` `a53cbb433` (PR 485); FINGER-SCROLL and NOISE-AND-QUALITY were merged here by their reviewers. Not to merge without the owner's word by this PR's number. Below: RELEASE-NEXT's body as written for PR 485, the two later parts, then RELEASE-NEXT-REVIEW's findings.

## RELEASE-NEXT-REVIEW (blind, of the whole): **one blocker open, B1**

Read at `ba40a884f` (the eight parts, RELEASE-NEXT's two commits, FINGER-SCROLL); `0d614a8aa` and `815b6b9f7` after it add NOISE-AND-QUALITY's documents only (gated green by its reviewer, GATE OK in 494 s). Fresh clone, README §Prerequisites and §Quick start's builds, `ingest/tools.sh`, `lab/av1/fetch_data.sh dbts_b1 usb_cine`, `scripts/demo-series.sh` (222 s).

* **Gate whole on `ba40a884f`: GATE OK in 710 s**; skipped by name: native painter and window checks (no lavapipe, Xvfb), the stacks end to end, the viewer's cross-codec arm and Firefox, the web host's check (no nginx on the host; the deploy image's own check ran).
* **The deploy image** built as `deploy/README.md` says (Docker Hub answered 429: `REGISTRY=mirror.gcr.io/library`, same digests; the proxy's CA as `BUILD_CA`), `EVERY_SERIES=1`, with `VISIT_REPORTS=1` and without. The list: two rows (dbts_b1 with single frames, groups of 8, exact, resolution preview; usb_cine with its view, exact, preview).
* **A visitor's tour**, this row's own probe (`claude/work-ledger:docs/queue/RELEASE-NEXT-REVIEW/visitor.mjs`), on dbts_b1 and usb_cine, a 1366×768 desktop and an emulated Pixel 7, reports on and off (8 tours): pick from the list; wheel (10 notches, 10 slices); a finger 160 px down then 80 up (20 then 10, at 8 px a slice); a pinch moves no slice; keys, Home, End; a slice asked lossless, its button gone after, 15 slices away and back, still lossless; `?strip=1`; cine 5 s; the report saved (schema 1, no address, study or URL in it); back to the list and the same view reopened, the ask not repeated. **Every claim held** on all 8; nginx kept 8 reports with reports on, `GET`/`POST /visit-report` 404 with them off. *Measured*, one run each, not timed against `main`.

**B1 (blocker): on a phone, the default bar loses the frame readout that `main` shows.** `main` on a Pixel 7 (412 CSS px) shows `frame 1 of 50 · client ts · deli…` beside cine and lossless; this branch adds `finger: slices` (94 px, FINGER-SCROLL) and `report ⤓` (68 px, the visit report), and the status line, which RELEASE-NEXT's rule makes give up its room first, is left 6 px wide: it reads `f.`. On a 320 px phone (iPhone SE's width) it is 0 px and **the report button ends at 398 of 320 px, off screen**, with no strip. Boxes, *measured* on both images (`bar.mjs`, the same series): status 215–404 on `main`, 320–326 here (Pixel 7); 215–312 on `main`, 320–320 here (320 px). RELEASE-NEXT's tour ran before FINGER-SCROLL was merged, so its 404-of-412 fit did not include the finger's button. Fix row RELEASE-NEXT-FIX appended: the bar on a narrow screen keeps `frame N of M` readable and every control on screen (a second row, shorter labels or icons, by the row's choice), checked at 320 and 412 px with the strip off and on.

Not blockers:

* **M1. The report's `firstPictureMs` is the first *exact* picture** (`controller.js`: set only when `info.exact === true` or a level picture), as `docs/adr/telemetry-in-production.md` §8 defines it. On the default delivery, an AV1 view, it is `null` for a visit with no lossless press, and the time of the first press's arrival otherwise (8.0–12.9 s in the tours, where the first picture came in about 0.6 s). The field's name reads as the first picture; the visit's first picture is not in the report. Rename it or add the first painted picture; for the next release.
* **N1.** On the emulated Pixel 7 the reports *sent* at a page hide carry the host browser's user agent (linux, Chromium 158) while the reports *saved* from the same tab carry the Pixel's (android, 153); likely Playwright's override not applied in the hide, not seen on a phone. Recorded only.
* **N2.** Space or Enter on the focused `report ⤓` button or the `send` box toggles cine instead (the page's key map skips only cine and lossless as targets). Keyboard only.
* **N3.** The 404 in the console on a host without reports (RELEASE-NEXT's, confirmed: one per page load).
* The body below: every claim I re-tried held, but two corrections. Drafts 481, 483 and 484 carried **no** pointer line (RELEASE-NEXT's status file says its comments were refused); this row adds them, pointing here. And "the report button stays on screen" on a phone holds at 412 px without the finger's button, not on this branch (B1).

## The two parts merged after PR 485 was opened

| part | what it does | reviewed |
| --- | --- | --- |
| `claude/finger-scroll` `4f32109c4` (`82eccd728`) | on a touch screen, one finger on the picture scrolls the slices (8 CSS px a slice, none skipped); two pinch to zoom and pan; a button switches the finger to window and level (Amendment 14) | FINGER-SCROLL-REVIEW: no blocker; M1 (a flick's leftover steps pull back after another input) is FINGER-SCROLL-FIX, on its own branch, unreviewed |
| `claude/noise-and-quality` `d83dba00f` (`0d614a8aa`) | a short section on noise, speckle and how good the views are, with sources | NOISE-AND-QUALITY-REVIEW: no blocker |

---

# RELEASE-NEXT's body (PR 485), as written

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


## In plain words (RELEASE-NEXT-REVIEW)

I took this branch as a stranger would: a fresh copy, the README's commands, the full check suite (green), and the server image the deployment uses, with a real breast tomosynthesis study and an ultrasound clip. Then I used it as a visitor on a laptop-sized screen and on an emulated phone: picked a study from the list, scrolled with the wheel, the keys and a finger, pinched, made a slice lossless and scrolled away and back, turned the live strip on, ran cine, saved the report and came back. All of that worked, every time. One thing is worse than today's `main`, and the rule for this review makes it a blocker: on a phone the bottom bar now carries two new buttons (the finger's mode and the report), and the line that says which slice you are on ("frame 1 of 50") is squeezed to nothing; on a small phone the report button even falls off the screen. It is a layout fix, not a design question, and a row for it is queued. Smaller: the report's "first picture" time is really the time of the first lossless picture, so on the normal view it is empty or misleading.
