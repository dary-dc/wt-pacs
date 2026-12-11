# COORDINATION-CHECK

The cloud check's log (`docs/queue-2026-11-30.md` Amendment 4): one dated entry a run, at most 12 lines.

## 2026-12-02 05:51 UTC
* Done since 12-02 00:00: SIMPLIFY-BUILD-ONE, RELEASE-PORT-378, RELEASE-WS-SWITCH, QUIC-TCP-SOURCES, WINDOW-V0-DESIGN and -REVIEW, VIEW-FILL-PHONE-DIAGNOSIS, LINK-PROFILES-MAP, DESIGN-PAGES-MAP (PR 465), SIMPLIFY-BUILD-VIEW (PR 466), SYSTEM-FLOW-REVIEW, DOCS-SYNC-RELEASE (PR 467), LARGE-SERIES-FIND, DESIGN-PAGES-DELIVERY.
* At risk: FIT-SWITCH `blocked` since 03:01, its PR not open (`claude/fit-switch` 8a95e52c1, body in its status file; an owner action): PREVIEW-RUN needs that PR merged, so FIT misses the release review unless the PR opens and is reviewed by 12-03 04:00.
* At risk: the window v0 chain (FIX 10:00, FIX-REVIEW 13:00, BUILD 22:00, TIMED 03:00, SWAP 05:00) also needs PR 458 merged; none of its prerequisites was started.
* At risk: no open PR is merged yet (451, 453, 458-467); their nine review rows are unstarted, seven due by 12:00-18:00, and RELEASE-REVIEW (04:00) takes only what merged. PR 466's 1.26x page-fill finding may need the owner's decision.
* At risk: PREVIEW-PROTOCOL (latest 12:00) and DEMO-METRICS (18:00, plus its own review) unstarted.
* Every open PR into `claude/eval-release` has a reviewing row (465 by DESIGN-PAGES-REVIEW). No row `started` without a commit for 3 h.
* Changed: WINDOW-V0-DESIGN-FIX, -FIX-REVIEW, CACHE-BUILD-MINIMAL-REVIEW and WINDOW-REFETCH-DIAGNOSIS-REVIEW moved up to just below WINDOW-V0-DESIGN-REVIEW (WINDOW-V0-BUILD needs each). Nothing held.

## 2026-12-02 09:55 UTC
* Done since 05:51: WINDOW-V0-DESIGN-FIX and -FIX-REVIEW (no blocker), CACHE-BUILD-MINIMAL-REVIEW (PR 458 merged), WINDOW-REFETCH-DIAGNOSIS-REVIEW (PR 453 merged; WINDOW-REFETCH-DECODING appended), WINDOW-V0-BUILD (PR 468), DESIGN-PAGES-CLIENT, -WIRE (PR 469), DESIGN-PAGES-REVIEW (17 blockers; fix rows appended), DEMO-METRICS (PR 470), PREVIEW-PROTOCOL.
* Running: WINDOW-V0-TIMED (heartbeat 09:36), SIMPLIFY-BUILD-RAW-REVIEW (09:48, merge of PR 459 staged). No `started` row is 3 h without a commit.
* At risk: 13 PRs open into `claude/eval-release`, only 458 and 453 merged today; ten review rows unstarted (PAUSED-REVIEW due 12:00) and RELEASE-REVIEW at 04:00 takes only what merged. PR 466's 1.26x page-fill finding may need the owner's decision.
* At risk: WINDOW-V0-SWAP (05:00) needs WINDOW-V0-BUILD-REVIEW, unstarted, and the TIMED verdict.
* At risk: FIT-SWITCH still `blocked` on the owner opening its PR; so PREVIEW-RUN cannot run before 12-03 05:00.
* Every open PR into `claude/eval-release` has a reviewing row; every review with blockers has its fix rows.
* Changed: WINDOW-V0-BUILD-REVIEW moved up to just below WINDOW-V0-BUILD (WINDOW-V0-SWAP needs it). PREVIEW-RUN held (status file says what the release does without it: nothing changes, the view stays the default).

## 2026-12-02 13:55 UTC
* Done since 09:55: WINDOW-V0-BUILD-REVIEW (B1; fix rows), WINDOW-V0-TIMED (swap refused), PREVIEW-PROTOCOL-REVIEW (fix rows), SIMPLIFY-BUILD-RAW-, -PAUSED-, RELEASE-PORT-378-, RELEASE-WS-SWITCH-REVIEW (PRs 459, 460, 463, 464 merged), SIMPLIFY-BUILD-ONE- and -VIEW-REVIEW (fix rows), SYSTEM-FLOW-FIX (PR 451 merged 13:50).
* Running: WS-VS-WT-CELLS, SYSTEM-FLOW-FIX-REVIEW, DOCS-SYNC-RELEASE-REVIEW (all heartbeats 13:45-13:49). No `started` row is 3 h without a commit.
* At risk: SIMPLIFY-BUILD-SETTINGS-REVIEW `blocked` since 11:41, review done with no blocker, only its push to `claude/eval-release` refused; the release has moved past 771e18524 since (459, 460, 463, 464, 451), so its merge needs redoing (Resume in its status file) before 04:00.
* At risk: RELEASE-ASKS-FIRST (latest 06:00 passed) waits on WINDOW-V0-SWAP, which waits on WINDOW-V0-BUILD-FIX and -FIX-REVIEW, unstarted; then its own build and review, all before RELEASE-REVIEW at 04:00.
* At risk: FIT-SWITCH still `blocked` on the owner opening its PR; PREVIEW-RUN stays held.
* At risk: eleven fix and review rows unstarted (WINDOW-REFETCH-DECODING and its review, DESIGN-PAGES-FIX and its review, DEMO-METRICS-REVIEW, the window, preview, ONE and VIEW fix pairs); open PRs 461, 462, 465-470 unmerged.
* Every open PR into `claude/eval-release` has a reviewing row; every review naming a blocker has its fix rows.
* Changed: WINDOW-V0-BUILD-FIX and -FIX-REVIEW moved up to just below WINDOW-V0-BUILD-REVIEW (WINDOW-V0-SWAP, then RELEASE-ASKS-FIRST, need them). Nothing held, nothing marked stalled.

## 2026-12-02 17:51 UTC
* Done since 13:55: SYSTEM-FLOW-FIX-REVIEW, DOCS-SYNC-RELEASE-REVIEW (PR 467 merged), WS-VS-WT-CELLS, WINDOW-V0-BUILD-FIX and -FIX-REVIEW (PR 468 merged, behind `?window=v0`), WINDOW-REFETCH-DECODING and -REVIEW (PR 471 merged), DESIGN-PAGES-FIX and -FIX-REVIEW (PRs 465, 469 merged), DEMO-METRICS-REVIEW (fix rows), WINDOW-V0-SWAP (refused by its rule; PR 472), PREVIEW-PROTOCOL-FIX.
* Running: RELEASE-ASKS-FIRST (gate, heartbeat 17:43), SIMPLIFY-BUILD-ONE-FIX (17:45), PREVIEW-PROTOCOL-FIX-REVIEW (17:47). No `started` row is 3 h without a commit.
* At risk: SIMPLIFY-BUILD-VIEW-FIX (latest 23:00) unclaimed and the largest left (merge the tip, redo C1, 12 timed rounds), then its review by 03:00; PR 466 is the release's one-view removal.
* At risk: DEMO-METRICS-FIX (01:00) and -FIX-REVIEW (04:00) unclaimed; without them PR 470 misses the release and the demo has no live panel.
* At risk: SIMPLIFY-BUILD-SETTINGS-REVIEW still `blocked` since 11:41 (no blocker found; only its merge, refused once, is left; its Resume says how to redo it on the moved tip). PR 461 stays out unless a session finishes it before 04:00.
* At risk: FIT-SWITCH still `blocked` on opening its PR; WINDOW-V0-SWAP opened PR 472 with `gh api` REST, so the same route may serve. PREVIEW-RUN stays held.
* Open PRs into `claude/eval-release` (461, 462, 466, 470, 472) each have a reviewing or fix row; every review naming a blocker has its fix rows. RELEASE-ASKS-FIRST appends its own review.
* Changed: nothing (the due rows already sit in deadline order); nothing held, nothing marked stalled.

## 2026-12-02 21:51 UTC
* Done since 17:51: SIMPLIFY-BUILD-ONE-FIX and -FIX-REVIEW (PR 462 merged), SIMPLIFY-BUILD-VIEW-FIX and -FIX-REVIEW (PR 466 merged), DEMO-METRICS-FIX, -FIX-REVIEW (B3), -FIX-2 and -FIX-2-REVIEW (PR 470 merged), WINDOW-V0-SWAP-REVIEW (PR 472 merged), PREVIEW-PROTOCOL-FIX-REVIEW, RELEASE-ASKS-FIRST-REVIEW (B1, B2; fix rows), CACHE-INV-DIGEST. The coordinator appended FIT-SWITCH-FIX and SIMPLIFY-BUILD-SETTINGS-FIX with their reviews (21:40).
* Running: RELEASE-ASKS-FIRST-FIX (heartbeat 21:33; the A6 arm's rows run to about 22:40, then the gate). No `started` row is 3 h without a commit.
* At risk: FIT-SWITCH-FIX unclaimed (latest 02:00; ten files to resolve, tests, timing, the gate, then the PR opened) and its review by 04:00; missed, `?delivery=` stays out of the release and PREVIEW-RUN stays held.
* At risk: RELEASE-ASKS-FIRST-FIX then its review must merge PR 473 by 04:00; missed, asks first stays out, said so in PR 450 (its brief).
* At risk: SIMPLIFY-BUILD-SETTINGS-FIX waits on FIT-SWITCH-FIX-REVIEW or 04:00 (latest 12:00), so PR 461 is likely outside RELEASE-REVIEW's set; its review stops if PR 450 has reached `main`.
* Open PRs into `claude/eval-release` (461, 473) each have a fix and review row; every review naming a blocker has its fix rows.
* Changed: nothing (the due rows already sit in deadline order above every Amendment 5 row); nothing held, nothing marked stalled.

## 2026-12-03 01:51 UTC
* Done since 21:51: RELEASE-ASKS-FIRST-FIX and -FIX-REVIEW (no blocker; PR 473 not merged by its rule, asks first stays out), FIT-SWITCH-FIX, -FIX-REVIEW (B1), -FIX-2 and -FIX-2-REVIEW (PR 474 merged), DOCS-GENERIC and -REVIEW (PR 475 merged), WINDOW-V1-COMMIT, -GROUPS, -KEPT-READ, -READER, CACHE-INV-DECODED, CACHE-INV-QUOTA.
* Running: SEVERAL-SERIES (gate, heartbeat 01:41; PR 476 open), SIMPLIFY-BUILD-SETTINGS-FIX (merge pushed 01:49), DEVICE-ROUND-RELEASE (local; branch commit 00:02). No `started` row is 3 h without a commit.
* At risk: SEVERAL-SERIES-REVIEW must merge PR 476 before RELEASE-REVIEW (04:00, or it waits to 07:00); the gate is still running.
* At risk: SIMPLIFY-BUILD-SETTINGS-FIX still has its gate, eight mutants and timing, then its review; PR 461 likely misses RELEASE-REVIEW.
* At risk: FIXTURES-GLANCE-REVIEW (latest 05:00) unclaimed again since 01:47; PREVIEW-RUN (latest 04:00, ~2 h of cells) due since 01:04, unclaimed.
* Open PRs into `claude/eval-release` (461, 473, 476) each have a reviewing or fix row; no review names an unfixed blocker.
* Changed: nothing; nothing held, nothing marked stalled, no row moved.

## 2026-12-03 03:55 UTC
* Done since 01:51: SEVERAL-SERIES (PR 476), -REVIEW (B1; fix rows), SEVERAL-SERIES-FIX (B1 closed; carries Amendment 7: `/` is the list with several series, `?series=<id>` the viewer with a way back, `/list` gone, one series opens at `/`), SIMPLIFY-BUILD-SETTINGS-FIX and -FIX-REVIEW (PR 461 merged 03:06), DEVICE-ROUND-3-PLAN.
* Running: SEVERAL-SERIES-FIX-REVIEW (heartbeat 03:44; gate rerun without dockerd after Docker Hub's 429), SCROLL-BACKLOG (claimed 03:47), DEVICE-ROUND-RELEASE (local). No `started` row is 2 h without a commit.
* At risk: FIXTURES-GLANCE-REVIEW `blocked` since 02:54: review done, gate green, only opening the PR from `claude/fixtures-at-a-glance` (still cc0e14c61) was refused; unopened by 09:30, `docs/studies.md` stays out.
* At risk: SCROLL-BACKLOG has reproduction, fix, mutation and its review to finish by 09:30; DEPLOY-STEPS and its review unclaimed (DEPLOY-STEPS due at 04:00 once PR 476's fix-review is done).
* RELEASE-REVIEW not claimed; nothing merged into `claude/eval-release` since 03:25. Open PRs 476 and 473 each have a reviewing row (473 stays out by its rule).
* Changed: DEPLOY-STEPS and -REVIEW moved up above WINDOW-V1-DESIGN (RELEASE-REVIEW needs them by 09:30). Nothing held, nothing marked stalled.

## 2026-12-03 05:51 UTC
* Done since 03:55: SEVERAL-SERIES-FIX-REVIEW (PR 476 merged 03:55, the release tip 759e4a11a), SCROLL-BACKLOG (no PR: refused), DEPLOY-STEPS (PR 477), WINDOW-V1-DESIGN, WINDOW-V1-DESIGN-REVIEW (B1, B2; fix rows), SEVERAL-SERIES-SETS (no PR: refused; its review merges after PR 450).
* Amendment 7 holds on the tip: with several series `/` is the list (nginx and `dev-server.py`), `/list` answers 404, the viewer links back to `/`, one series opens at `/`.
* Running: DEPLOY-STEPS-REVIEW (B1, M1-M3 fixed on its branch; gate on the merged tree, heartbeat 05:48), SCROLL-BACKLOG-REVIEW (wasm-pack, then the gate; heartbeat 05:48), DEVICE-ROUND-RELEASE (local). No `started` row is 2 h without a commit.
* At risk: SCROLL-BACKLOG-REVIEW has the gate, the blind checks and opening its PR left before 09:30; missed, the scroll fix waits for what follows PR 450.
* At risk: FIXTURES-GLANCE-REVIEW still `blocked` since 02:54 on opening its PR only (review done, no blocker); unopened by 09:30, `docs/studies.md` stays out.
* RELEASE-REVIEW not claimed; nothing merged into `claude/eval-release` since 03:55. Open PRs 477 and 473 each have a reviewing row (473 stays out by its rule); every review naming a blocker has its fix rows.
* Changed: nothing; nothing held, nothing marked stalled, no row moved, no status file removed.

## 2026-12-03 07:51 UTC
* Done since 05:51: DEPLOY-STEPS-REVIEW (PR 477 merged 05:59), SCROLL-BACKLOG-REVIEW (B1; fix rows), SCROLL-BACKLOG-FIX, WINDOW-V1-DESIGN-FIX and -FIX-REVIEW (no blocker), SEVERAL-SERIES-SETS-REVIEW (PR 479 merged 07:39, the release tip 5ef5da302).
* Amendment 7 still holds on the tip: PRs 477 and 479 touch no route; nginx rewrites `/` to the list when several series are served, `/list` stays in the 404 checks.
* Running: SCROLL-BACKLOG-FIX-REVIEW (no blocker; gate on the merged tree, heartbeat 07:47), DEVICE-ROUND-MOBILE (claimed 07:46), DEVICE-ROUND-RELEASE (local). No `started` row is 2 h without a commit.
* At risk: FIXTURES-GLANCE-REVIEW `blocked` since 02:54 on opening its PR only; the tip has moved past ca3383225, so the opener re-checks the merge. Unopened by 09:30, `docs/studies.md` stays out.
* At risk: PR 478 must merge before RELEASE-REVIEW claims (09:30 at the latest), else the scroll fix waits for PR 450.
* RELEASE-REVIEW not claimed; merges since 05:51 (477, 479) came before any claim. Open PRs 478 and 473 each have a reviewing row (473 stays out by its rule); no review names an unfixed blocker.
* Changed: nothing; nothing held, nothing marked stalled, no row moved, no status file removed.

## 2026-12-03 09:55 UTC
* Done since 07:51: SCROLL-BACKLOG-FIX-REVIEW (PR 478 merged 07:52, the release tip bd36b2be1), DEVICE-ROUND-MOBILE (kit on its branch, no PR), FIXTURES-PHILIPS (no PR: refused), LARGE-PREVIEW-THEORY, ROUND2-HARNESS-FIX.
* RELEASE-REVIEW claimed 09:27 on bd36b2be1; nothing has merged into `claude/eval-release` since 07:47. Amendment 7 still holds: no route changed since 07:39.
* Running: RELEASE-REVIEW (gate rerun, heartbeat 09:48), PREVIEW-RUN (counted run to about 12:00), FIXTURES-PHILIPS-REVIEW (claimed 09:47), DEVICE-ROUND-RELEASE (local). No `started` row is 2 h without a commit.
* At risk: RELEASE-REVIEW (latest 12:30) has the gate rerun and PR 450's body left; THURSDAY-BRIEF waits on it or 13:00.
* At risk: FIXTURES-PHILIPS-REVIEW's PR is unopened (refused) and cannot merge into `claude/eval-release` before PR 450 (Amendment 8): its verdict waits for the coordinator.
* Open PR 473 has its reviewing row (stays out by its rule); no review names an unfixed blocker.
* Changed: FIXTURES-GLANCE-REVIEW held (its PR unopened at the cutoff; the release goes without `docs/studies.md`, merged after PR 450). Nothing marked stalled, no row moved, no status file removed.

## 2026-12-03 11:55 UTC
* Done since 09:55: RELEASE-REVIEW (no blocker on `c5b811b9b`; PR 450 open for the owner's merge), FIXTURES-PHILIPS-REVIEW (no blocker; PR unopened, merges after PR 450), THURSDAY-BRIEF, ROUND2-MEMORY-READ, PHONE-BUILD-M17 (PR 480), EXACT-FRAME-STAGES, PREVIEW-RUN.
* Nothing has merged into `claude/eval-release` since 07:47; after RELEASE-REVIEW's claim only its own doc commits landed. Amendment 7 holds on the tip: nginx rewrites `/` to the list with several series, `/list` stays in the 404 checks.
* Running: PHONE-BUILD-M17-REVIEW (heartbeat 11:47; merges after PR 450 by its row), PHONE-BUILD-M5 (heartbeat 11:37), DEVICE-ROUND-RELEASE (local). No `started` row is 2 h without a commit.
* Due, unclaimed: PREVIEW-RUN-REVIEW (from 12:00), LEDGER-GENERIC, then eleven Amendment 5 rows past their 12-03 04:00 latest and WT-STATUS, PAINT-EDGE-ROW with their reviews.
* At risk for the queue's close (12-04 23:59): those sixteen rows need about one worker-hour each; at three workers an hour they fit, with no slack for a fix loop.
* Open PRs 480 and 473 each have a reviewing row (473 stays out by its rule); no review names an unfixed blocker.
* Changed: nothing; nothing held, nothing marked stalled, no row moved, no status file removed (PR 450 not merged, so FIXTURES-GLANCE-REVIEW stays held).

## 2026-12-03 13:55 UTC
* Done since 11:55: PHONE-BUILD-M17-REVIEW (no blocker; PR 480 merges after PR 450), PHONE-BUILD-M5 (PR refused, body on the ledger), WINDOW-V1-PATH and -PATH-REVIEW (no blocker), WINDOW-V1-FAST, -FAST-REVIEW (B1, B2; fix rows), LIST-ONE-ROW, -REVIEW (B1; fix rows), WINDOW-V1-TAIL, COLOUR-VIEW-OPTIONS, LEDGER-GENERIC, PREVIEW-RUN-REVIEW (B1; fix rows).
* Nothing has merged into `claude/eval-release` since RELEASE-REVIEW's own doc commits (tip `c5b811b9b`, 10:02); PR 450 still open. Amendment 7 holds on the tip: no route changed since 07:39.
* Running: MEMORY-CHURN-CLOUD (heartbeat 13:44), DEVICE-ROUND-RELEASE (local, its desktop half the owner's). No `started` row is 2 h without a commit.
* Due, unclaimed: LIST-ONE-ROW-FIX, WINDOW-V1-FAST-FIX, PREVIEW-RUN-FIX, WINDOW-ONE-PAGE (latest 20:00), then their reviews, then eleven Amendment 5 rows, WT-STATUS and PAINT-EDGE-ROW with their reviews.
* At risk: PHONE-BUILD-M5-REVIEW (latest 12-04 12:00) waits on its PR being opened from `docs/queue/PHONE-BUILD-M5/pr-body.md`; cloud sessions are refused PRs, so it needs the owner's hand.
* At risk for the close (12-04 23:59): about 23 rows left, about one worker-hour each; at three workers an hour they fit, slack thin if more fix loops open.
* Open PRs into `claude/eval-release`: 480 and 473, each reviewed (473 stays out by its rule); every review naming a blocker has its fix rows.
* Changed: nothing; nothing held, nothing marked stalled, no row moved, no status file removed (PR 450 not merged, so FIXTURES-GLANCE-REVIEW stays held).

## 2026-12-03 17:55 UTC
* Done since 13:55: WINDOW-V1-FAST-FIX and -FIX-REVIEW, PREVIEW-RUN-FIX, WINDOW-ONE-PAGE, -REVIEW (B1, B2) and -FIX, LIST-ONE-ROW-FIX and -FIX-REVIEW (no blocker), WINDOW-TWO-DESIGNS, MEMORY-CHURN-CLOUD, -REVIEW, -FIX, -FIX-REVIEW (no blocker), SCROLL-UX, SCROLL-FEEL, VIEW-FEEL, WINDOW-RULES, -REVIEW, -FIX, -FIX-REVIEW (no blocker), FRAME-RING, -REVIEW (B1, B2), WINDOW-STRIP (PR 481), -THIN, -REVIEW (B1; fix rows), VISIT-REPORT (PR 483), PHONE-WARM-READ.
* Nothing has merged into `claude/eval-release` since RELEASE-REVIEW's doc commits (tip `c5b811b9b`); PR 450 still open. Amendment 7 holds on the tip: no route changed since 07:39.
* Running: FRAME-RING-WHY (heartbeat 17:48), DEVICE-ROUND-RELEASE (local). No `started` row is 2 h without a commit.
* Due, unclaimed: VISIT-REPORT-REVIEW (latest 12-04 04:00), WINDOW-STRIP-FIX and its review, VIEW-FEEL-REVIEW, WINDOW-ONE-PAGE-FIX-REVIEW, PREVIEW-RUN-FIX-REVIEW, PR-450-READ-REVIEW; FRAME-RING-FIX waits on FRAME-RING-WHY's word.
* At risk: PHONE-BUILD-M5-REVIEW (latest 12-04 12:00) still waits on its PR being opened by the owner's hand.
* At risk for the close (12-04 23:59): about 23 rows left (eight above, fifteen Amendment 5 rows); at three workers an hour they fit; what is open at the close moves to `docs/queue-2026-12-05.md`, which no worker reads yet.
* Open PRs into `claude/eval-release`: 473, 480, 481 reviewed; 483 has VISIT-REPORT-REVIEW; 482 (a second read of PR 450) had no reviewing row.
* Changed: PR-450-READ-REVIEW appended (row after VISIT-REPORT-REVIEW, brief at the end); nothing held, nothing marked stalled, no row moved, no status file removed (PR 450 not merged).

## 2026-12-03 21:55 UTC
* Done since 17:55: WINDOW-STRIP-FIX and -FIX-REVIEW (B1 closed), VISIT-REPORT-REVIEW (B1), -FIX and -FIX-REVIEW (no blocker), FRAME-RING-WHY, PR-450-READ-REVIEW (no blocker), VIEW-FEEL-REVIEW, WINDOW-ONE-PAGE-FIX-REVIEW, DEVICE-ROUND-RELEASE, LOSSLESS-STAYS (PR 484) and -REVIEW (no blocker), PHONE-TOUR.
* PR 450 merged into `main` (20:57, `cf8e0176a`, the tree of `c5b811b9b`); nothing merged into `claude/eval-release` after RELEASE-REVIEW's claim but its own doc commits. Amendment 7 holds on `main`: nginx rewrites `/` to the list when several series are served.
* Running: EXACT-PATH-OPTIONS (heartbeat 21:49). No `started` row is 2 h without a commit.
* Due, unclaimed: PHONE-TOUR-REVIEW (latest 12-04 08:00), PREVIEW-RUN-FIX-REVIEW, DESIGN-MAP-STALE (its need, PR 450 merged, now met), then the Amendment 5 rows, WT-STATUS and PAINT-EDGE-ROW with their reviews.
* At risk: PHONE-BUILD-M5-REVIEW (latest 12-04 12:00) still waits on its PR being opened by hand; FIXTURES-GLANCE-REVIEW stays held, its merge now the owner's (into `main`).
* At risk for the close (12-04 23:59): about 18 rows, about one worker-hour each, fit at three workers an hour; `docs/queue-2026-12-05.md` still has no reader.
* Open PRs into `claude/eval-release` (473, 480 to 484) each have a reviewing row; no review names an unfixed blocker. Their base is `main` now (Amendment 13); retargeting is the coordinator's.
* Changed: FRAME-RING-FIX and -FIX-REVIEW held (FRAME-RING-WHY does not say the slots are worth taking up; they stay unmerged, the handed-over frame stands). Nothing marked stalled, no row moved, no status file removed.

## 2026-12-04 01:55 UTC
* Done since 21:55: NOISE-AND-QUALITY and -REVIEW, FINGER-SCROLL, -REVIEW (M1), -FIX and -FIX-REVIEW (all merged into `claude/release-2026-12-03`), PHONE-TOUR-FIX, -REVIEW (no blocker), FINGER-PHONE-CHECK, RELEASE-NEXT, -REVIEW (B1; PR 487 opened), RELEASE-NEXT-FIX, -FIX-REVIEW (B2), -FIX-2 (PR 488), DESIGN-MAP-STALE (PR 486) and -REVIEW (no blocker), PREVIEW-RUN-FIX-REVIEW (no blocker), EXACT-PATH-OPTIONS, OPEN-FROM-LIST, PAIR-CHECK-PLACE.
* Merges into the dated branch after RELEASE-NEXT-REVIEW's claim (23:17): FINGER-SCROLL-FIX only (23:47), which Amendment 15 and its row admit; nothing since 00:02. PR 488 is a fix of the blockers B1 and B2 the release's review chain names. Amendment 7 holds on the dated tip: nginx rewrites `/` to the list when several series are served, `?series=` opens the viewer.
* Running: RELEASE-NEXT-FIX-2-REVIEW (01:46), ROUND-PLAN-REVALIDATE (01:30), MIDDLE-PHONE-BENCH (01:47). No `started` row is 2 h without a commit.
* At risk: PR 487 is past its 01:00 mark, waiting on RELEASE-NEXT-FIX-2-REVIEW (latest 09:00), then the owner's word; PHONE-SCREEN and FINGER-CHECK-READ (latest 18:00) wait on that word.
* At risk: PHONE-BUILD-M5-REVIEW (latest 12:00) still waits on its PR being opened by hand.
* At risk for the close (23:59): about 19 rows left (nine Amendment 5 rows, WT-STATUS, PAINT-EDGE-ROW, CLIP-RATE, PAIR-CHECK-PLACE-REVIEW and their reviews); they fit at three workers an hour. `docs/queue-2026-12-05.md` still has no reader.
* Open PRs into `claude/eval-release` (473, 480 to 484), 486 to 488 each have a reviewing row; every review naming a blocker has its fix rows.
* Changed: nothing; nothing held, nothing marked stalled, no row moved, no status file removed.

## 2026-12-04 03:55 UTC
* Done since 01:55: RELEASE-NEXT-FIX-2-REVIEW (no blocker; PR 488 merged into `claude/release-2026-12-03`, tip `1d02a7188`), ROUND-PLAN-REVALIDATE, MIDDLE-PHONE-BENCH (PR 489), CLIP-RATE, PAIR-CHECK-PLACE-REVIEW (B1, B2; fix rows appended), FULL-SCREEN, LOSSLESS-LOST.
* Nothing merged into the dated branch since 02:04, before Amendment 16 closed it; `main` still `cf8e0176a`. PR 487 ready, waits for the owner's word by its number.
* For the next release, reviewed or in review: `claude/full-screen` (FULL-SCREEN-REVIEW running), `claude/clip-rate`, `claude/lossless-lost`, `claude/pair-check-place` (its fix due); none merged, as Amendment 16 says.
* Running: PHONE-SCREEN (heartbeat 03:48), FULL-SCREEN-REVIEW (03:44). No `started` row is 2 h without a commit.
* Due, unclaimed: FINGER-CHECK-READ, HARDWARE-TABLE, LOSSLESS-LOST-REVIEW, REPORT-FIRST-PICTURE, PAIR-CHECK-PLACE-FIX (since 02:41), CLIP-RATE-REVIEW, ROUND-PLAN-REVALIDATE-REVIEW, MIDDLE-PHONE-BENCH-REVIEW, then the Amendment 5 rows, WT-STATUS and PAINT-EDGE-ROW.
* At risk: PHONE-BUILD-M5-REVIEW (latest 12:00) still waits on its PR being opened by hand, into a base `main` replaced. PR-BASES waits on PR 487's merge.
* Open PRs: 486, 487, 489 and 473, 480 to 485 each have a reviewing row; every review naming a blocker has its fix rows. `queue-2026-12-05.md` rows start 12-05 00:00.
* Changed: nothing; nothing held, nothing marked stalled, no row moved, no status file removed.

## 2026-12-04 05:55 UTC
* Done since 03:55: PHONE-SCREEN, FULL-SCREEN-REVIEW (no blocker), FINGER-CHECK-READ, HARDWARE-TABLE (PR 490 into `main`), LOSSLESS-LOST-REVIEW (B1; fix rows), LOSSLESS-LOST-FIX, REPORT-FIRST-PICTURE.
* `main` still `cf8e0176a`; `claude/release-2026-12-03` still `1d02a7188` (02:04), nothing merged after Amendment 16 closed it. PR 487 ready, waits for the owner's word by its number.
* For the next release, reviewed with no blocker: `claude/full-screen`, `claude/clip-rate` (its review due); in a fix loop: `claude/lossless-lost` (fix done, review due), `claude/pair-check-place` (fix due since 02:41), `claude/report-first-picture` (review running, B1 found).
* Running: REPORT-FIRST-PICTURE-REVIEW (heartbeat 05:49). No `started` row is 2 h without a commit.
* Due, unclaimed: LOSSLESS-LOST-FIX-REVIEW, EXACT-LEVERS, OPEN-DIAL-FIRST, LIST-ON-SCREEN, then PAIR-CHECK-PLACE-FIX (latest 20:00), its review (22:00) and CLIP-RATE-REVIEW (20:00); at three workers an hour they fit.
* At risk: PHONE-BUILD-M5-REVIEW (latest 12:00) still waits on its PR being opened by hand; PR-BASES waits on PR 487's merge; ROUND-PLAN-REVALIDATE-REVIEW and MIDDLE-PHONE-BENCH-REVIEW (20:00) sit low in the table.
* Open PRs: 486, 487, 489 and 473, 480 to 485 each have a reviewing row; 490 had none.
* Changed: HARDWARE-TABLE-REVIEW (PR 490), PHONE-SCREEN-REVIEW and FINGER-CHECK-READ-REVIEW appended after HARDWARE-TABLE, briefs at the end. Nothing held, nothing marked stalled, no row moved, no status file removed.

## 2026-12-04 07:55 UTC
* Done since 05:55: REPORT-FIRST-PICTURE-REVIEW (B1; fix rows), HARDWARE-TABLE-REVIEW (B1), -FIX and -FIX-REVIEW (no blocker), PHONE-SCREEN-REVIEW (B1), PHONE-SCREEN-FIX, FINGER-CHECK-READ-REVIEW (no blocker).
* `main` still `cf8e0176a`; `claude/release-2026-12-03` still `1d02a7188` (02:04), nothing merged after Amendment 16 closed it. PR 487 ready, waits for the owner's word by its number; PR 490 (docs, into `main`) and 486 reviewed with no blocker, each waits for the owner's word.
* For the next release, reviewed with no blocker: `claude/full-screen`; review due: `claude/clip-rate`, `claude/lossless-lost` (fix done); fix due: `claude/pair-check-place`, `claude/report-first-picture`; `claude/phone-screen` (a design) waits on its fix's review.
* Running: nothing. No `started` row of an open queue file; none to mark stalled.
* Due, unclaimed, in order: PHONE-SCREEN-FIX-REVIEW, LOSSLESS-LOST-FIX-REVIEW, REPORT-FIRST-PICTURE-FIX (latest 18:05), EXACT-LEVERS, OPEN-DIAL-FIRST, LIST-ON-SCREEN, then PAIR-CHECK-PLACE-FIX (20:00) and CLIP-RATE-REVIEW (20:00); at three workers an hour they fit, so no row moved.
* At risk: PHONE-BUILD-M5-REVIEW (latest 12:00) still waits on its PR being opened by hand; PR-BASES waits on PR 487's merge; ROUND-PLAN-REVALIDATE-REVIEW and MIDDLE-PHONE-BENCH-REVIEW (20:00) sit low in the table.
* Open PRs: 486, 487, 489, 490 and 473, 480 to 485 each have a reviewing row; every review naming a blocker has its fix rows. `queue-2026-12-05.md` rows start 12-05 00:00.
* Changed: nothing; nothing held, nothing marked stalled, no row moved, no status file removed.

## 2026-12-04 09:55 UTC
* Done since 07:55: PHONE-SCREEN-FIX-REVIEW, LOSSLESS-LOST-FIX-REVIEW, REPORT-FIRST-PICTURE-FIX and -FIX-REVIEW, each with no blocker.
* `main` still `cf8e0176a`; `claude/release-2026-12-03` still `1d02a7188` (02:04), nothing merged after Amendment 16 closed it. PR 487 ready, waits for the owner's word by its number; 486 and 490 reviewed with no blocker, each waits for the owner's word.
* For the next release, reviewed with no blocker: `claude/full-screen`, `claude/lossless-lost`, `claude/report-first-picture`, `claude/phone-screen` (a design); review due: `claude/clip-rate`; fix due: `claude/pair-check-place`. None merged.
* Running: EXACT-LEVERS (heartbeat 09:28, loopback rows), OPEN-DIAL-FIRST (claimed 09:46, from the dated tip). No `started` row is 2 h without a commit.
* Due, unclaimed, in order: LIST-ON-SCREEN, PAIR-CHECK-PLACE-FIX (latest 20:00), its review (22:00), CLIP-RATE-REVIEW, ROUND-PLAN-REVALIDATE-REVIEW and MIDDLE-PHONE-BENCH-REVIEW (20:00); at three workers an hour they fit, so no row moved.
* At risk: PHONE-BUILD-M5-REVIEW, WT-STATUS and PAINT-EDGE-ROW (latest 12:00) will pass it: the first waits on its PR opened by hand, the other two are taken last. PR-BASES and DEMO-DEPLOY wait on PR 487's merge.
* Open PRs: 486, 487, 489, 490 and 473, 480 to 485 each have a reviewing row; every review naming a blocker has its fix rows. `queue-2026-12-05.md` rows start 12-05 00:00.
* Changed: nothing; nothing held, nothing marked stalled, no row moved, no status file removed.

## 2026-12-04 11:55 UTC
* Done since 09:55: LIST-ON-SCREEN (a design), OPEN-DIAL-FIRST (PR 491 into `main`), PAIR-CHECK-PLACE-FIX (B1, B2 closed), CLIP-RATE-REVIEW (no blocker), OPEN-DIAL-FIRST-REVIEW (B1; fix rows), EXACT-LEVERS, EXACT-LEVERS-REVIEW (B1; fix rows).
* `main` still `cf8e0176a`; `claude/release-2026-12-03` still `1d02a7188` (02:04), nothing merged after Amendment 16 closed it. PR 487 ready, waits for the owner's word by its number; 486 and 490 reviewed with no blocker, each waits for it too.
* For the next release, reviewed with no blocker: `claude/full-screen`, `claude/lossless-lost`, `claude/report-first-picture`, `claude/clip-rate`, `claude/phone-screen` (a design); review due: `claude/pair-check-place`; fix due: `claude/open-dial-first`, `claude/exact-levers`. None merged.
* Running: LIST-PRELOAD (cell running, last commit 11:34). No `started` row is 2 h without a commit.
* Due, unclaimed: OPEN-DIAL-FIRST-FIX, EXACT-LEVERS-FIX, PAIR-CHECK-PLACE-FIX-REVIEW (latest 22:00), ROUND-PLAN-REVALIDATE-REVIEW and MIDDLE-PHONE-BENCH-REVIEW (20:00), LIST-ON-SCREEN-REVIEW; at three workers an hour they fit, so no row moved.
* At risk: PHONE-BUILD-M5-REVIEW, WT-STATUS and PAINT-EDGE-ROW pass their 12:00 latest unclaimed (the first still waits on its PR opened by hand). PR-BASES and DEMO-DEPLOY wait on PR 487's merge.
* Open PRs: 486, 487, 489, 490, 491 and 473, 480 to 485 each have a reviewing row; every review naming a blocker has its fix rows.
* Changed: LIST-ON-SCREEN-REVIEW appended after LIST-ON-SCREEN, its brief at the end (the design had no reviewing row). Nothing held, nothing marked stalled, no other row moved, no status file removed.

## 2026-12-04 13:55 UTC
* Done since 11:55: LIST-PRELOAD (PR 492 into `main`), OPEN-DIAL-FIRST-FIX, EXACT-LEVERS-FIX (B1; fix rows), EXACT-LEVERS-FIX-2, LIST-ON-SCREEN-REVIEW (B1; fix rows), PAIR-CHECK-PLACE-FIX-REVIEW (no blocker; merged into `claude/release-2026-12-04` as Amendment 17 allows), PHONE-SCREEN-BUILD, PHONE-SCREEN-LOOK. OPEN-DIAL-FIRST-FIX-REVIEW has written its findings (B1; fix rows appended).
* `main` is `ab2cc0fb0`, PR 487 merged on the owner's word (Amendment 19); nothing else reached it. `claude/release-2026-12-03` still `1d02a7188`, nothing merged after Amendment 16 closed it.
* For the release of 12-04, on `claude/release-2026-12-04` at `ad9d634cb`: seven merges plus `claude/pair-check-place`; `claude/phone-screen-build` waits on PHONE-SCREEN-BUILD-REVIEW (due 13:50, first of every due row). RELEASE-1204 running (heartbeat 13:42, gate and the deploy image next; latest 18:00), its review after PHONE-SCREEN-BUILD-REVIEW or 17:00.
* Running: RELEASE-1204, OPEN-DIAL-FIRST-FIX-REVIEW (findings in, 13:50). No `started` row is 2 h without a commit.
* At risk: PR-BASES's row still reads "not before 12-05 00:00" while Amendment 19 makes it due now; the amendment is the newest word. PHONE-BUILD-M5-REVIEW, WT-STATUS and PAINT-EDGE-ROW are past their 12:00 latest (the first still has no PR opened by hand). ROUND-PLAN-REVALIDATE-REVIEW and MIDDLE-PHONE-BENCH-REVIEW (20:00) sit behind about ten due rows; at three workers an hour they fit, and no later deadline depends on them.
* Open PRs: 486, 489 to 492 and 473, 480 to 485 each have a reviewing row; every review naming a blocker has its fix rows.
* Changed: nothing; nothing held, nothing marked stalled, no row moved, no status file removed.

## 2026-12-04 17:55 UTC
* Done since 13:55: PHONE-SCREEN-BUILD-REVIEW (B1 fixed by the reviewer, merged into `claude/release-2026-12-04`), RELEASE-1204 (draft PR 493, checks green), OPEN-DIAL-FIRST-FIX-REVIEW (B1; fix rows), OPEN-DIAL-FIRST-FIX-2 and its review, EXACT-LEVERS-FIX-2-REVIEW, LIST-PRELOAD-REVIEW, LIST-ON-SCREEN-FIX, -FIX-REVIEW (B1; fix rows), -FIX-2 and its review, LIST-PHONE-GATE (`e981d67e4` green), LOSSLESS-BACK, FRAME-COPY and its review; every review after the first rounds ended with no blocker.
* `main` is `ab2cc0fb0` (PR 487, the owner's word); nothing else reached it. `claude/release-2026-12-03` still `1d02a7188`, nothing merged after Amendment 16 closed it. `claude/release-2026-12-04` is `c299b0c32` (14:27), no merge since PHONE-SCREEN-BUILD-REVIEW's.
* For the release of 12-04: PR 493 as it stands, plus `claude/list-phone` (`6ddd1cc3c`, last push 16:36, so its hour has passed) through LIST-PHONE-REVIEW from 19:00; the release's branch moved by one docs commit since the list branched, not a base to wait on. For the release after, reviewed with no blocker: PR 491, PR 492, `claude/exact-levers`, `claude/frame-copy`; LOSSLESS-BACK-REVIEW running (heartbeat 17:50).
* At risk: RELEASE-1204-REVIEW (latest 22:00) waits on LIST-PHONE-REVIEW, not before 19:00, and a whole-branch review with the gate; it can pass 22:00. FULL-SCREEN-CHECK-FIX has been due since 14:22 and is unclaimed (latest 12-05 20:00). ROUND-PLAN-REVALIDATE-REVIEW and MIDDLE-PHONE-BENCH-REVIEW pass their 20:00; PHONE-BUILD-M5-REVIEW, WT-STATUS and PAINT-EDGE-ROW are past their latest. PR-BASES waits for 12-05 00:00 by its row.
* Open PRs into `main` (486, 490 to 493) each have a reviewing row; every review naming a blocker has its fix rows. No `started` row of an open queue file is 2 h without a commit.
* Changed: nothing; nothing held, nothing marked stalled, no row moved, no status file removed.

## 2026-12-05 17:55 UTC
* Done since 12-04 17:55 (a pause from about 19:30 to 15:45 between): LIST-PHONE-REVIEW (merged into `claude/release-2026-12-04`, gate green), PHONE-BUILD-M5-REVIEW and ROUND-PLAN-REVALIDATE-REVIEW (no blocker), LOSSLESS-BACK-REVIEW (no blocker; M2 to LOSSLESS-BACK-M2), MIDDLE-PHONE-BENCH-REVIEW (B1; fix rows), RELEASE-1204-REVIEW (no blocker), FULL-SCREEN-CHECK-FIX, LOSSLESS-BACK-M2, PHONE-SCREEN-DEFECTS.
* `main` still `ab2cc0fb0`; `claude/release-2026-12-03` still `1d02a7188`; `claude/release-2026-12-04` still `abc59e2c7`, the reviewed tip, nothing merged after it. PR 493 waits for the owner's "merge #493". No `claude/release-2026-12-07` yet.
* For RELEASE-1207, reviewed with no blocker: PR 491, PR 492, PR 486, PR 490; review running: LOSSLESS-BACK-M2-REVIEW (heartbeat 17:49); review due: PHONE-SCREEN-DEFECTS-REVIEW, FULL-SCREEN-CHECK-FIX-REVIEW; FRAME-PACK-DEFAULT running (17:45).
* Running: LOSSLESS-BACK-M2-REVIEW, FRAME-PACK-DEFAULT; none 2 h without a commit, none marked stalled.
* At risk: merged onto `abc59e2c7`, `claude/lossless-back`, `claude/frame-copy` and `claude/full-screen-check-fix` conflict in `docs/lines/client.md` alone; `claude/open-dial-first` and `claude/list-preload` also in `client/viewer/list.js` (both), `viewer.js`, `deploy/web-files.sh`, `client/README.md`: RELEASE-1207 resolves them, the gate after. TELEMETRY-ONE-STEP (latest 20:00) and MIDDLE-PHONE-BENCH-FIX unclaimed.
* Open PRs into `main` (486, 490 to 493) each have a reviewing row; every review naming a blocker has its fix rows.
* Changed: FULL-SCREEN-CHECK-FIX-REVIEW moved above RELEASE-1207 (which carries its branch); PHONE-TOUR-RECOVERED-REVIEW appended after PR-BASES, its brief at the end (the recovered `claude/phone-tour` commits had no reviewing row). Nothing held, nothing marked stalled, no status file removed.

## 2026-12-05 21:55 UTC
* Done since 17:55: LOSSLESS-BACK-M2-REVIEW, PHONE-SCREEN-DEFECTS-REVIEW, FRAME-PACK-DEFAULT and its review (D adopted), PR450-OPEN-POINTS (four rows and their reviews), FULL-SCREEN-CHECK-FIX-REVIEW, PR-BASES (PRs 480 and 482 onto `main`), PHONE-TOUR-RECOVERED-REVIEW, RELEASE-1207 (PR 494), RELEASE-1207-REVIEW (B1; fix rows), EXACT-FAILED-BLOCKED (PR 495) and its review; every review but RELEASE-1207-REVIEW ended with no blocker.
* `main` still `ab2cc0fb0`; `claude/release-2026-12-03` still `1d02a7188`; `claude/release-2026-12-04` still `abc59e2c7`, the reviewed tip, nothing merged after it. PR 493 waits for the owner's "merge #493".
* For the next release: `claude/release-2026-12-07` (PR 494, six reviewed branches and a load-time fix PR 493 also needs), green at `e6121d69a`; RELEASE-1207-FIX running (gate on `972b5fe3b`, heartbeat 21:42), its review next; then "merge #494" is the owner's.
* Reviewed, no blocker, in no release and no row carries it: `claude/exact-failed-blocked` (PR 495). PR 495's base is `claude/release-2026-12-04`, which is closed: it must not be merged there; RELEASE-1207 allowed it to join 12-07 by 12-08 06:00 "through a later row", and none exists yet; the coordinator's call.
* Running: RELEASE-1207-FIX, REVISIT-COST (rounds 6 to 20, heartbeat 21:48); none 2 h without a commit, none marked stalled.
* At risk: TELEMETRY-ONE-STEP (past its 12-05 20:00 latest), EXACT-RACE-C and MIDDLE-PHONE-BENCH-FIX stay unclaimed, outside Amendment 21's order; no later deadline depends on them. HELD-WRITES and NATIVE-OFF, then `queue-2026-12-05.md`'s rows (COLOUR-PIXELS and QG-MODALITY-SURVEY latest 12-06 12:00) fit at three workers an hour.
* Open PRs into `main` (480, 482, 486, 490 to 494) and into the dated branches (495) each have a reviewing row; every review naming a blocker has its fix rows.
* Changed: nothing; nothing held, nothing marked stalled, no row moved, no status file removed.

## 2026-12-06 01:55 UTC
* Done since 21:55: RELEASE-1207-FIX and its review (no blocker, gate on `972b5fe3b`), REVISIT-COST with its review, FIX, FIX-2 and their reviews (the last no blocker), HELD-WRITES and NATIVE-OFF (PR 496) with their reviews (no blocker), COLOUR-PIXELS, STABLE-V0-SWEEP (twelve rows and their reviews), MODES-ONE (PR 497), TRANSPORT-LINE, CLIENT-DOCS-TRUE, US-ELEMENT-DIRECTION, TELEMETRY-ONE-STEP and its review (B1; fix rows).
* `main` still `ab2cc0fb0`; `claude/release-2026-12-03` `1d02a7188`, `claude/release-2026-12-04` `abc59e2c7`, `claude/release-2026-12-07` `972b5fe3b`: nothing merged into any after its closing word. PRs 495 and 496 still name the closed 12-04 branch as base; neither is merged, and RELEASE-V0-GATHER now carries both.
* Ready: PR 493 and PR 494 (reviewed, no blocker) wait for the owner's "merge #493" and "merge #494". For RELEASE-V0-GATHER (12-08): 495, 496, and the sweep's rows as their reviews pass.
* Running: EXACT-RACE-C (heartbeat 01:45), ENDPOINT-ORIGIN (claimed 01:46); none 2 h without a commit, none marked stalled.
* At risk: QG-MODALITY-SURVEY and COLOUR-VIEW-MEASURE (latest 12-06 12:00 and 12-07 12:00) sit behind about forty of Amendment 22's and 23's rows, by Amendment 22's order; not moved. COLOUR-PIXELS measured and appended no review of its own (Amendment 4); its output is on the ledger, not a branch, so none appended here: the coordinator's call. TELEMETRY-ONE-STEP's M2 waits for the owner.
* Open PRs into `main` (480, 482, 486, 490 to 494, 497) and into the dated branches (495, 496) each have a reviewing row; every review naming a blocker has its fix rows.
* Changed: US-ELEMENT-DIRECTION-REVIEW appended after US-ELEMENT-DIRECTION, its brief at the end (`claude/us-element` and its two pre-registered phone protocols had no reviewing row). Nothing held, nothing marked stalled, no other row moved, no status file removed.

## 2026-12-06 03:55 UTC
* Done since 01:55: EXACT-RACE-C, ENDPOINT-ORIGIN with its review (B1) and FIX (PR 499), ENDPOINT-ADMISSION with its review (B1; fix rows), ACCESS-OPTIONS with its review (blocker; fix rows) and FIX, DEPLOY-PLAIN-HTTP (PR 498) and its review (no blocker), DEP-AUDIT, MODES-ONE-REVIEW (B1-B3), MODES-ONE-FIX and its review (no blocker), TELEMETRY-ONE-STEP-FIX and its review (no blocker).
* `main` still `ab2cc0fb0`; `claude/release-2026-12-03` `1d02a7188`, `-12-04` `abc59e2c7`, `-12-07` `972b5fe3b`: nothing merged into any after its closing word. PRs 495 and 496 (base 12-04) and 498, 499 (base 12-07) are drafts, not merged; RELEASE-V0-GATHER carries them.
* Ready: PR 493 and PR 494 wait for the owner's "merge #493" and "merge #494". For RELEASE-V0-GATHER (12-08): 495, 496, 498, `claude/telemetry-one-step`, and the sweep's rows as their reviews pass.
* Running: EXACT-RACE-C-REVIEW, EXACT-RACE-RUN, MODES-ONE-RUN, ENDPOINT-ADMISSION-FIX, CERT-RENEWAL; heartbeats 03:46 to 03:50, none stalled.
* At risk: QG-MODALITY-SURVEY (latest 12-06 12:00) and COLOUR-VIEW-MEASURE (12-07 12:00) still sit behind about forty rows by Amendment 22's order. DELETE-FILL-CANCEL (latest 12-06 20:00) and its siblings start from `claude/release-2026-12-04`, which `-12-07` now contains and extends; a worker may branch from the newer tip. TRANSPORT-LINE-REVIEW's row says its branch joins RELEASE-1207, which is done: RELEASE-V0-GATHER takes it only if its status says *for the next release*.
* Open PRs into `main` (480, 482, 486, 490 to 494, 497) and into the dated branches (495, 496, 498, 499) each have a reviewing row; every review naming a blocker has its fix rows.
* Changed: nothing; nothing held, nothing marked stalled, no row moved, no status file removed.

## 2026-12-06 05:55 UTC
* Done since 03:55: EXACT-RACE-C-REVIEW, ENDPOINT-ORIGIN-FIX-REVIEW, ENDPOINT-ADMISSION-FIX with its review (PR 501), ACCESS-OPTIONS-FIX-REVIEW, CERT-RENEWAL (PR 500) with its review (B1, B2), FIX and FIX-REVIEW, DEP-AUDIT with its review (B1, B2) and FIX, CODE-FRESH (PR 502) with its review (B1), FSYNC-PACK with its review, CI-RELEASE-TRIGGER with its review (B1, B2) and FIX, TRANSPORT-LINE-REVIEW (B1, B2); every other review ended with no blocker, and each blocker has its fix rows.
* `main` still `ab2cc0fb0`; `claude/release-2026-12-03` `1d02a7188`, `-12-04` `abc59e2c7`, `-12-07` `972b5fe3b`: nothing merged into any after its closing word. PRs 495, 496 (base 12-04) and 498 to 502 (base 12-07) are drafts, not merged; RELEASE-V0-GATHER carries them.
* Ready: PR 493 and PR 494 wait for the owner's "merge #493" and "merge #494". For RELEASE-V0-GATHER (12-08): 495, 496, 498 to 501, `claude/telemetry-one-step`, `claude/fsync-pack`, and the rest of the sweep's rows as their reviews pass.
* Running: EXACT-RACE-RUN (last commit 04:57), MODES-ONE-RUN, GATE-FLAKES, HEALTH-PROBE, CODE-FRESH-FIX, DEP-AUDIT-FIX-REVIEW; none 2 h without a commit, none marked stalled.
* At risk: QG-MODALITY-SURVEY (latest 12-06 12:00) and COLOUR-VIEW-MEASURE (12-07 12:00) still sit behind Amendment 22's rows by its order. TRANSPORT-LINE-FIX's row still says its branch joins RELEASE-1207, which is done: RELEASE-V0-GATHER takes it only if its status says *for the next release*. CODE-FRESH (PR 502) is the owner's choice, not a standing merge.
* Open PRs into `main` (480, 482, 486, 490 to 494, 497) and into the dated branches (495, 496, 498 to 502) each have a reviewing row.
* Changed: nothing; nothing held, nothing marked stalled, no row moved, no status file removed.

## 2026-12-06 07:55 UTC
* Done since 05:55: GATE-FLAKES, HEALTH-PROBE with its review (B1), FIX and FIX-REVIEW, CODE-FRESH-FIX-REVIEW, DEP-AUDIT-FIX-REVIEW, CI-RELEASE-TRIGGER-FIX-REVIEW, CLIENT-DOCS-TRUE-REVIEW (B1), FIX and FIX-REVIEW, TRANSPORT-LINE-FIX and its review, EXACT-RACE-RUN with its review (B1), FIX and FIX-REVIEW, EXACT-RACE-C-REDIAL, MODES-ONE-RUN, US-ELEMENT-DIRECTION-REVIEW (B1-B4; fix rows appended); every other review ended with no blocker.
* `main` still `ab2cc0fb0`; `claude/release-2026-12-03` `1d02a7188`, `-12-04` `abc59e2c7`, `-12-07` `972b5fe3b`: nothing merged into any after its closing word. PRs 495, 496 (base 12-04) and 498 to 502 (base 12-07) are drafts, not merged; no new PR since 502.
* Ready: PR 493 and PR 494 wait for the owner's "merge #493" and "merge #494". For RELEASE-V0-GATHER (12-08): 495, 496, 498 to 502, `claude/telemetry-one-step`, `claude/fsync-pack`, the health probe, the transport line's fix, and the sweep's rows as their reviews pass.
* Running: GATE-FLAKES-REVIEW, EXACT-RACE-C-REDIAL-REVIEW, EXACT-RACE-LOSS, MODES-ONE-RUN-REVIEW; last commits 07:42 to 07:49, none stalled.
* At risk: QG-MODALITY-SURVEY (latest 12-06 12:00, unclaimed) and COLOUR-VIEW-MEASURE (12-07 12:00) still sit behind Amendment 22's rows by its order; no later deadline in the open queues depends on them, so not moved. US-ELEMENT-DIRECTION-FIX (latest 12-06 20:00) gates the ultrasound phone rows.
* Open PRs into `main` (480, 482, 486, 490 to 494, 497) and into the dated branches (495, 496, 498 to 502) each have a reviewing row.
* Changed: nothing; nothing held, nothing marked stalled, no row moved, no status file removed.

## 2026-12-06 09:55 UTC
* Done since 07:55: US-ELEMENT-DIRECTION-FIX with its review, MODES-ONE-RUN-FIX with its review, EXACT-RACE-C-REDIAL-REVIEW, GROUP-HOLD-LOSS (one-line fix), DELETE-LAB-HOOKS with its review, DELETE-FILL-CANCEL, DELETE-OWN-WORKER, ELEMENT-STEP, FMP4-WT with its review, EXACT-SWAP-DESIGN, US-CODEC-STANDARD; every review ended with no blocker.
* `main` still `ab2cc0fb0`; `claude/release-2026-12-03` `1d02a7188`, `-12-04` `abc59e2c7`, `-12-07` `972b5fe3b`: nothing merged into any after its closing word. PRs 495, 496 (base 12-04) and 498 to 502 (base 12-07) are drafts, not merged; no new PR since 502.
* Ready: PR 493 and PR 494 wait for the owner's "merge #493" and "merge #494". For RELEASE-V0-GATHER (12-08): 495, 496, 498 to 502, `claude/telemetry-one-step`, `claude/fsync-pack`, the health probe, the transport line's fix, `claude/group-hold-loss` once its review passes. API-V0-OPTIONS' needs are now done.
* Running: ASK-BOUND, CELL-PROFILES, ELEMENT-COLOUR-MATCH, ELEMENT-STEP-REVIEW, EXACT-RACE-LOSS, GROUP-HOLD-LOSS-REVIEW, HEAD-FIRST-AGAINST-P; last commits 09:19 to 09:46, none stalled.
* At risk: QG-MODALITY-SURVEY (latest 12-06 12:00, unclaimed) and COLOUR-VIEW-MEASURE (12-07 12:00) still sit behind Amendment 22's rows by its order; not moved. HEAD-FIRST-AGAINST-P's cell C waits for a clip's source.
* Open PRs into `main` (480, 482, 486, 490 to 494, 497) and into the dated branches (495, 496, 498 to 502) each have a reviewing row.
* Changed: four review rows appended beside the rows they review, briefs at the end: DELETE-FILL-CANCEL-REVIEW, DELETE-OWN-WORKER-REVIEW, EXACT-SWAP-DESIGN-REVIEW, US-CODEC-STANDARD-REVIEW (each done with no reviewing row). Nothing held, nothing marked stalled, no row moved, no status file removed.

## 2026-12-06 11:55 UTC
* Done since 09:55: CELL-PROFILES with its review, ASK-BOUND with its review, ELEMENT-COLOUR-MATCH with its review (B1), FIX and FIX-REVIEW, DELETE-FILL-CANCEL-REVIEW (B1-B3) and FIX, DELETE-OWN-WORKER-REVIEW, US-CODEC-STANDARD-REVIEW, ELEMENT-STEP-FIX with its review, GROUP-HOLD-LOSS-REVIEW, EXACT-RACE-LOSS with its review (B1), FIX and FIX-REVIEW, EXACT-SWAP-DESIGN-REVIEW (B1, B2), FIX and FIX-REVIEW (new B3; FIX-2 rows appended), UDP-PORT-REACH; every other review ended with no blocker.
* `main` still `ab2cc0fb0`; `claude/release-2026-12-03` `1d02a7188`, `-12-04` `abc59e2c7`, `-12-07` `972b5fe3b`: nothing merged into any after its closing word. PRs 495, 496 and 498 to 502 are drafts, not merged; no new PR since 502.
* Ready: PR 493 and PR 494 wait for the owner's "merge #493" and "merge #494". For RELEASE-V0-GATHER (12-08): 495, 496, 498 to 502, `claude/telemetry-one-step`, `claude/fsync-pack`, the health probe, the transport line's fix, `claude/group-hold-loss`, `claude/delete-own-worker`, `claude/delete-lab-hooks`; `claude/delete-fill-cancel` once its FIX-REVIEW passes. ASK-BOUND is a wire change and EXACT-RACE-LOSS's C against A a trade-off: both the owner's.
* Running: DELETE-FILL-CANCEL-FIX-REVIEW, IW-REAL-RTT; last commits 11:48 and 11:49, none stalled.
* At risk: QG-MODALITY-SURVEY passes its latest (12-06 12:00) unclaimed, and COLOUR-VIEW-MEASURE (12-07 12:00) waits too, behind Amendment 22's rows by its order; no later deadline depends on them, so not moved. SURVIVAL-DEVICE-PROTOCOL, LINK-RECORD, API-V0-OPTIONS and HW-CLIP-KIT are due with their needs done, next in order. HEAD-FIRST-AGAINST-P is blocked on the cine cell's source. UDP-PORT-REACH (a recommendation on the deploy's ports, done in three minutes) has no review; its output is on the ledger, not a branch: the coordinator's call.
* Open PRs into `main` (480, 482, 486, 490 to 494, 497) and into the dated branches (495, 496, 498 to 502) each have a reviewing row.
* Changed: nothing; nothing held, nothing marked stalled, no row moved, no status file removed.

## 2026-12-06 13:55 UTC
* Done since 11:55: IW-REAL-RTT with its review (B1; fix rows appended), DELETE-FILL-CANCEL-FIX-REVIEW (no blocker; the decoders' rebuild not run, Docker Hub 429), EXACT-SWAP-DESIGN-FIX-2 and -FIX-3 with their reviews (B4, then B5; FIX-4 rows appended), SURVIVAL-DEVICE-PROTOCOL with its review, LINK-RECORD, API-V0-OPTIONS with its review, QG-MODALITY-SURVEY, COLOUR-VIEW-MEASURE (not worth building as written) with its review, MIDDLE-PHONE-BENCH-FIX with its review (B2; FIX-2 rows appended), HW-CLIP-KIT (software only).
* `main` still `ab2cc0fb0`; `claude/release-2026-12-03` `1d02a7188`, `-12-04` `abc59e2c7`, `-12-07` `972b5fe3b`: nothing merged into any after its closing word. PRs 495, 496 and 498 to 502 are drafts, not merged; no new PR since 502.
* Ready: PR 493 and PR 494 wait for the owner's "merge #493" and "merge #494". For RELEASE-V0-GATHER (12-08): as at 11:55, with `claude/delete-fill-cancel` now reviewed clean.
* Running: HW-CLIP-KIT-REVIEW, IW-REAL-RTT-FIX, LINK-RECORD-REVIEW, SURVIVAL-KIT; last commits 13:40 to 13:49, none stalled.
* At risk: QG-MODALITY-MEASURE (latest 12-07 23:00) needs QG-MODALITY-SURVEY reviewed by the coordinator, who is away; no row can stand in for that. UDP-PORT-REACH still has no review (the coordinator's call). HEAD-FIRST-AGAINST-P is blocked on the cine cell's source.
* Open PRs into `main` (480, 482, 486, 490 to 494, 497) and into the dated branches (495, 496, 498 to 502) each have a reviewing row.
* Changed: nothing; nothing held, nothing marked stalled, no row moved, no status file removed.

## 2026-12-06 17:55 UTC
* Done since 13:55: LINK-RECORD-REVIEW (B1), FIX and FIX-REVIEW; HW-CLIP-KIT-REVIEW (B1), FIX and FIX-REVIEW; IW-REAL-RTT-FIX with its review; EXACT-SWAP-DESIGN-FIX-4 with its review; MIDDLE-PHONE-BENCH-FIX-2 (review B3), FIX-3 and FIX-3-REVIEW; SURVIVAL-KIT with its review (B1), FIX and FIX-REVIEW; OUTAGE-WITHHELD-FIX with its review; MANIFEST-PRELOAD (PR 504) and PACS-SYNC-MR2 (PR 503) with their reviews; PAGE-CELL-LEVEL with its review (one blocker, fixed in it); BROWSER-DRAWN with its review; PREVIEW-BY-LINK with its review (B1), FIX and FIX-REVIEW; DBT-HW-VIEW with its review (B1) and FIX; CLIENT-CALLS-T with its review (B1), FIX and FIX-REVIEW; US-PROTOCOL-COPIES with its review (B1, B2; fix rows appended); DIGEST-TWO-HOSTS.
* `main` still `ab2cc0fb0`; `claude/release-2026-12-03` `1d02a7188`, `-12-04` `abc59e2c7`, `-12-07` `972b5fe3b`: nothing merged into any after its closing word. New since 13:55: PRs 503 and 504 into `main`, drafts, each reviewed with no blocker; nothing merged.
* Ready: PR 493 and PR 494 wait for the owner's "merge #493" and "merge #494"; PR 503 for the owner's word. For RELEASE-V0-GATHER (12-08): as at 13:55, plus `claude/manifest-preload` and `claude/outage-withheld`, both reviewed clean.
* Running: FAULT-BENCH (heartbeat 17:35), US-CLIP-CELLS (17:48); none stalled. PR-TIDY and LATER-PASS (11-18) belong to closed queues, left as they are.
* At risk: DBT-HW-VERDICT and ELEMENT-STEP-PHONE (their reviews latest 12-08 02:00, before the reset) wait on DBT-HW-VIEW-FIX-REVIEW and US-PROTOCOL-COPIES-FIX with its review, both placed above them. QG-MODALITY-MEASURE (12-07 23:00) still needs the coordinator's reading of the survey. UDP-PORT-REACH still unreviewed (the coordinator's call). HEAD-FIRST-AGAINST-P blocked on the cine cell's source.
* Open PRs into `main` (480, 482, 486, 490 to 494, 497, 503, 504) and into the dated branches (495, 496, 498 to 502) each have a reviewing row; PR 490's head moved to `e1c20db1e` (DBT-HW-VIEW-FIX), its FIX-REVIEW due.
* Changed: DIGEST-TWO-HOSTS-REVIEW appended beside DIGEST-TWO-HOSTS, brief before FAULT-BENCH's (done with no reviewing row). Nothing held, nothing marked stalled, no row moved, no status file removed.

## 2026-12-06 21:55 UTC
* Done since 17:55: FAULT-BENCH with its review; US-CLIP-CELLS with its review, FIX-REVIEW and FIX-2 with its review; DBT-HW-VIEW-FIX-REVIEW; DBT-HW-VERDICT with its review (discard for V0 proposed); US-PROTOCOL-COPIES-FIX with its review; ELEMENT-STEP-PHONE with its review; WT-STATUS (PR 505) with its review; PAINT-EDGE-ROW (PR 506) with its review; WT-STATS-ENGINES with its review; HW-COST-SPLIT with its review (B1), FIX; DIGEST-TWO-HOSTS-REVIEW; ARCHIVE-POLICY-TRADEOFF; RECOMMENDED-ROWS-BRIEF; CACHE-COLD-READ. Every review ended with no blocker but HW-COST-SPLIT's, whose fix rows exist.
* `main` still `ab2cc0fb0`; `claude/release-2026-12-03` `1d02a7188`, `-12-04` `abc59e2c7`, `-12-07` `972b5fe3b`: nothing merged into any after its closing word. New since 17:55: PRs 505 and 506 (into `claude/eval-release`), 507 (into `main`), drafts; nothing merged.
* Ready: PR 493 and PR 494 wait for the owner's "merge #493" and "merge #494"; PRs 503 and 504 for the owner's word. For RELEASE-V0-GATHER (12-08): as at 17:55, plus PRs 505 and 506 once retargeted (their base `claude/eval-release` is already in `main`; WT-STATUS-REVIEW: only `docs/lines/codecs.md` conflicts).
* Running: ELEMENT-SEEK-DECODES (21:49), HW-COST-SPLIT-FIX-REVIEW (21:38), MIGRATION-OFFICIAL (21:50); none stalled.
* At risk: PAINT-EDGE-ROW-REVIEW's F1 (10-25 µs a paint slower on a software renderer, read as not a blocker) needs the coordinator's word under the rule that a slowdown blocks. QG-MODALITY-MEASURE (12-07 23:00) still needs the coordinator's reading of the survey. UDP-PORT-REACH still unreviewed (the coordinator's call). HEAD-FIRST-AGAINST-P blocked on the cine cell's source. PR 505's and 506's base is stale (the coordinator's call, not a row's).
* Open PRs into `main` (480, 482, 486, 490 to 494, 497, 503, 504, 507) and into the dated branches (495, 496, 498 to 502) each have a reviewing row; PR 490's head moved to `471c46efa` (HW-COST-SPLIT-FIX), its review running.
* Changed: nothing; nothing held, nothing marked stalled, no row moved, no status file removed.

## 2026-12-07 01:55 UTC
* Done since 21:55: ELEMENT-SEEK-DECODES with its review (B1), FIX and FIX-REVIEW; NOISE-Q-PREVIEW with its review (B1, B2), FIX and FIX-REVIEW; PREVIEW-MODEL-GENERAL with its review (B1, B2, M1), FIX and FIX-REVIEW; HW-COST-SPLIT-FIX-REVIEW (B2), FIX-2 and FIX-2-REVIEW; CACHE-COLD-READ-REVIEW; MIGRATION-OFFICIAL-REVIEW; DBT-HW-TRY with its review (B1), FIX and FIX-REVIEW; COLOUR-RANGE-ENGINES with its review; DECODED-CACHE-WORTH with its review. Every blocker has its fix row, each closed.
* `main` still `ab2cc0fb0`; `claude/release-2026-12-03` `1d02a7188`, `-12-04` `abc59e2c7`, `-12-07` `972b5fe3b`: nothing merged into any after its closing word; `claude/release-2026-12-08` not yet cut (RELEASE-V0-GATHER, 12-08 12:00). No new PR since 507; all open PRs drafts.
* Ready: PR 493 and PR 494 wait for the owner's "merge #493" and "merge #494"; PRs 503, 504 and 507 (reviewed clean) for the owner's word. For RELEASE-V0-GATHER (12-08): as at 21:55, plus `claude/migration-official` and `claude/hardware-table` at `85e4ea1d8`, both reviewed with no blocker open.
* Running: DECODER-STATE-REUSE (01:45), WINDOW-SIZE-TRADE (01:49); none stalled. Next due from 02:30: EXACT-SWAP-COMPARE, MIGRATION-PHONE-CELL, RANGE-10BIT-COSTS, DECODED-CACHE-PROTOCOL-2, each with its needs done; PHONE-ROUND-PREP waits on the last three's reviews (latest 12-08 03:30).
* At risk: QG-MODALITY-MEASURE (latest 12-07 23:00) still needs the coordinator's reading of the survey. PAINT-EDGE-ROW-REVIEW's F1 and UDP-PORT-REACH's review remain the coordinator's call; PR 505's and 506's stale base too. HEAD-FIRST-AGAINST-P blocked on the cine cell's source.
* Open PRs into `main` (480, 482, 486, 490 to 494, 497, 503, 504, 507) and into the dated branches (495, 496, 498 to 502) each have a reviewing row; PR 490's head `85e4ea1d8` is the one DBT-HW-TRY-FIX-REVIEW read.
* Changed: nothing; nothing held, nothing marked stalled, no row moved, no status file removed.

## 2026-12-07 03:55 UTC
* Done since 01:55: DECODER-STATE-REUSE with its review (B1), FIX and FIX-REVIEW (no blocker); WINDOW-SIZE-TRADE with its review (B1, B2) and FIX; EXACT-SWAP-COMPARE with its review (two blockers) and FIX; MIGRATION-PHONE-CELL with its review (two blockers); RANGE-10BIT-COSTS with its review (B1); DECODED-CACHE-PROTOCOL-2 with its review (one blocker). Every blocker has its fix row and review.
* `main` still `ab2cc0fb0`; `claude/release-2026-12-03` `1d02a7188`, `-12-04` `abc59e2c7`, `-12-07` `972b5fe3b`: nothing merged into any after its closing word; `-12-08` not yet cut. No new PR since 507; its head moved to `8145ec5c0` (MIGRATION-PHONE-CELL), which its review read.
* Ready: PRs 493 and 494 wait for the owner's "merge #493" and "merge #494"; 503, 504 and 507 for the owner's word. For RELEASE-V0-GATHER (12-08): as at 01:55; `claude/migration-official` once MIGRATION-PHONE-CELL-FIX-REVIEW closes.
* Running: none (LATER-PASS and PR-TIDY belong to closed queues). Due now: EXACT-SWAP-COMPARE-FIX-REVIEW, WINDOW-SIZE-TRADE-FIX-REVIEW, RANGE-10BIT-COSTS-FIX; MIGRATION-PHONE-CELL-FIX and DECODED-CACHE-PROTOCOL-2-FIX from 04:00.
* At risk: PHONE-ROUND-PREP (latest 12-08 02:00) waits on four fix loops; they are due from now, its window from 07:30, so not moved. CANDIDATES-STATE and DISCARDED-RECORD wait on EXACT-SWAP-COMPARE-FIX-REVIEW. QG-MODALITY-MEASURE (latest 12-07 23:00) still needs the coordinator's reading of the survey. PAINT-EDGE-ROW-REVIEW's F1, UDP-PORT-REACH's review and PR 505's and 506's stale base remain the coordinator's call. HEAD-FIRST-AGAINST-P blocked on the cine cell's source.
* Changed: nothing; nothing held, nothing marked stalled, no row moved, no status file removed.

## 2026-12-07 05:55 UTC
* Done since 03:55: EXACT-SWAP-COMPARE-FIX-REVIEW and WINDOW-SIZE-TRADE-FIX-REVIEW (no blocker); RANGE-10BIT-COSTS-FIX and DECODED-CACHE-PROTOCOL-2-FIX, each with its review (no blocker); MIGRATION-PHONE-CELL-FIX with its review (B3; FIX-2 and its review appended beside it).
* `main` still `ab2cc0fb0`; `claude/release-2026-12-03` `1d02a7188`, `-12-04` `abc59e2c7`, `-12-07` `972b5fe3b`: nothing merged into any after its closing word; `-12-08` not yet cut. No new PR since 507; its head moved to `e6d88a1b9` (MIGRATION-PHONE-CELL-FIX-2), whose review is queued.
* Ready: PRs 493 and 494 wait for the owner's "merge #493" and "merge #494"; 503, 504 and 507 for the owner's word. For RELEASE-V0-GATHER (12-08): as at 03:55; `claude/migration-official` once MIGRATION-PHONE-CELL-FIX-2-REVIEW closes.
* Running: MIGRATION-PHONE-CELL-FIX-2 (heartbeat 05:42, gate running); not stalled. Due from 07:30: TILES-REUSE, CANDIDATES-STATE (its needs now done), then DISCARDED-RECORD; PHONE-ROUND-PREP waits only on MIGRATION-PHONE-CELL-FIX-2-REVIEW.
* At risk: QG-MODALITY-MEASURE (latest 12-07 23:00) still needs the coordinator's reading of the survey. PAINT-EDGE-ROW-REVIEW's F1, UDP-PORT-REACH's review and PR 505's and 506's stale base remain the coordinator's call. HEAD-FIRST-AGAINST-P blocked on the cine cell's source.
* Changed: nothing; nothing held, nothing marked stalled, no row moved, no status file removed.

## 2026-12-07 07:55 UTC
* Done since 05:55: MIGRATION-PHONE-CELL-FIX-2 with its review (B3 closed, no blocker); TILES-REUSE (theory, `claude/tiles-reuse` at `1143189ae`, no PR); CANDIDATES-STATE (the two tables on `docs/lines/codecs.md` and `client.md`). Their reviews are in the table, untaken.
* `main` still `ab2cc0fb0`; `claude/release-2026-12-03` `1d02a7188`, `-12-04` `abc59e2c7`, `-12-07` `972b5fe3b`: nothing merged into any after its closing word; `-12-08` not yet cut. No new PR since 507; its head `265ba3a7b` is the one FIX-2-REVIEW read.
* Ready: PRs 493 and 494 wait for the owner's "merge #493" and "merge #494"; 503, 504 and 507 for the owner's word. For RELEASE-V0-GATHER (12-08): as at 05:55, plus `claude/migration-official` (its fix loop closed with no blocker open).
* Running: PHONE-ROUND-PREP (heartbeat 07:45; every need done). Due now: TILES-REUSE-REVIEW, CANDIDATES-STATE-REVIEW, DISCARDED-RECORD (its need met).
* At risk: QG-MODALITY-MEASURE (latest 12-07 23:00) still needs the coordinator's reading of the survey. PAINT-EDGE-ROW-REVIEW's F1, UDP-PORT-REACH's review and PR 505's and 506's stale base remain the coordinator's call. HEAD-FIRST-AGAINST-P blocked on the cine cell's source.
* Changed: nothing; nothing held, nothing marked stalled, no row moved, no status file removed.

## 2026-12-07 09:55 UTC
* Done since 07:55: TILES-REUSE-REVIEW (B1), FIX and FIX-REVIEW (no blocker); CANDIDATES-STATE-REVIEW (B1-B3), FIX and FIX-REVIEW (no blocker); PHONE-ROUND-PREP with its review (B1-B4), FIX and FIX-REVIEW (B5, B6; FIX-2 and its review appended beside it); DISCARDED-RECORD with its review (B1) and FIX. Every blocker has its fix row and review.
* `main` still `ab2cc0fb0`; `claude/release-2026-12-03` `1d02a7188`, `-12-04` `abc59e2c7`, `-12-07` `972b5fe3b`: nothing merged into any after its closing word; `-12-08` not yet cut. No new PR since 507; no open PR's head moved since 07:55.
* Ready: PRs 493 and 494 wait for the owner's "merge #493" and "merge #494"; 503, 504 and 507 for the owner's word. For RELEASE-V0-GATHER (12-08): as at 07:55, plus `claude/tiles-reuse` (theory, its fix loop closed).
* Running: none. Due now: DISCARDED-RECORD-FIX-REVIEW; PHONE-ROUND-PREP-FIX-2 from 10:00 (latest 12-08 04:00), then its review (latest 06:00).
* At risk: PHONE-ROUND-PREP's third loop is the last before the phone round; two windows remain before the 12-08 04:00 reset. QG-MODALITY-MEASURE (latest 12-07 23:00) still needs the coordinator's reading of the survey. PAINT-EDGE-ROW-REVIEW's F1, UDP-PORT-REACH's review and PR 505's and 506's stale base remain the coordinator's call. HEAD-FIRST-AGAINST-P blocked on the cine cell's source.
* Changed: nothing; nothing held, nothing marked stalled, no row moved, no status file removed.

## 2026-12-07 11:55 UTC
* Done since 09:55: DISCARDED-RECORD-FIX-REVIEW (no blocker; two counts corrected); PHONE-ROUND-PREP-FIX-2 with its review (B5, B6 closed, no blocker, three nits). Every fix loop of Amendment 24 is closed.
* `main` still `ab2cc0fb0`; `claude/release-2026-12-03` `1d02a7188`, `-12-04` `abc59e2c7`, `-12-07` `972b5fe3b`: nothing merged into any after its closing word; `-12-08` not yet cut. No new PR since 507; no open PR's head moved since 09:55.
* Ready: PRs 493 and 494 wait for the owner's "merge #493" and "merge #494"; 503, 504 and 507 for the owner's word. The phone round's run card (PHONE-ROUND-PREP) is ready for the owner's Galaxy S23 and laptop. For RELEASE-V0-GATHER (12-08 12:00): as at 09:55.
* Running: none; no cloud row due. The rows left are local (the phone, a host, an Apple device), held or blocked, plus RELEASE-V0-GATHER and its review from 12-08 12:00.
* At risk: QG-MODALITY-MEASURE (latest 12-07 23:00) still needs the coordinator's reading of the survey. PAINT-EDGE-ROW-REVIEW's F1, UDP-PORT-REACH's review and PR 505's and 506's stale base remain the coordinator's call. HEAD-FIRST-AGAINST-P blocked on the cine cell's source. Both queue files close 12-09 23:59; no successor listed yet.
* Changed: nothing; nothing held, nothing marked stalled, no row moved, no status file removed.

## 2026-12-07 13:55 UTC
* Done since 11:55: the coordinator accepted QG-MODALITY-SURVEY and released QG-MODALITY-MEASURE (latest now 12-08 03:30); PAINT-EDGE-ROW-REVIEW's F1 ruled not a blocker. UDP-PORT-REACH-REVIEW (B1, B2) and its FIX (done 13:45); SNAPPED-QUAD (adopted on its branch, SwiftShader only, GPU cells owed locally; draft PR 508 into `claude/paint-edge-row`, as its brief allows).
* `main` still `ab2cc0fb0`; `claude/release-2026-12-03` `1d02a7188`, `-12-04` `abc59e2c7`, `-12-07` `972b5fe3b`: nothing merged into any after its closing word; `-12-08` not yet cut. New PR 508 only; no other open PR's head moved since 11:55.
* Ready: PRs 493 and 494 wait for the owner's "merge #493" and "merge #494"; 503, 504 and 507 for the owner's word. For RELEASE-V0-GATHER (12-08 12:00): as at 11:55.
* Running: QG-MODALITY-MEASURE (heartbeat 13:33, DBT cells coding); not stalled. Due now: UDP-PORT-REACH-FIX-REVIEW, SNAPPED-QUAD-REVIEW.
* At risk: QG-MODALITY-MEASURE's timed rows and its review must fit before 12-08 03:30 and 12:00. PR 505's and 506's stale base remain the coordinator's call; PR 508 sits on 506. HEAD-FIRST-AGAINST-P blocked on the cine cell's source. Both queue files close 12-09 23:59; no successor listed yet.
* Changed: nothing; nothing held, nothing marked stalled, no row moved, no status file removed.

## 2026-12-07 17:55 UTC
* Done since 13:55: UDP-PORT-REACH-FIX-REVIEW and SNAPPED-QUAD-REVIEW (no blocker); RELEASE-V0-GATHER (17 merges into `claude/release-v0`, draft PR 509) with its review (no blocker); DEP-SERDE-JSON with its review (merged into the release, the audit green); TELEMETRY-ONE-STEP-ONTO-V0 with its review (no blocker); QG-MODALITY-MEASURE with its review (no blocker); LAB-HOST-DESIGN, NET-CLIENT-ACTIONS; FIXTURE-SEARCH (proposals, the owner's). The phone round's missing cells: ELEMENT-PLAY-PROBE, DBT-HW-G8, WEBGPU-10BIT-PROBE, COLOUR-CELLS-DECODER, each with its review (no blocker open; COLOUR-CELLS-DECODER-REVIEW fixed its own B1); SW-ARM-COSTS; HW-ENERGY-PROTOCOL with its review (B1, B2; FIX and FIX-REVIEW in the table beside it).
* `main` still `ab2cc0fb0`; `claude/release-2026-12-03` `1d02a7188`, `-12-04` `abc59e2c7`, `-12-07` `972b5fe3b`: nothing merged into any after its closing word. `claude/release-v0` `77ee2a51e`: only the gather's merges and DEP-SERDE-JSON-REVIEW's, each reviewed. New PR 509 (`claude/release-v0` into `main`, draft); PR 490's head moved to `27dac67af` (documents of the hardware rows).
* Ready for the release: `claude/telemetry-one-step-v0` `e6071d06c` (review closed, no blocker, base `77ee2a51e` unmoved) waits for a RELEASE-V0-GATHER-2, which is the coordinator's to append. PR 509 waits for the owner's word; closing the carried PRs into `main` is theirs.
* Running: DECODED-STORE-ARMS (heartbeat 17:47), WINDOW-SLIDING-ARM (17:46); not stalled. Due now: SW-ARM-COSTS-REVIEW, HW-ENERGY-PROTOCOL-FIX, then LAB-HOST-DESIGN-REVIEW and NET-CLIENT-ACTIONS-REVIEW.
* At risk: PHONE-CARD-COMPLETE (from 12-08 04:00, latest 06:00) needs the energy fix loop, both arms and their reviews by 04:00, or leaves them out by name. PHONE-ROUND-SITTING-1 (local, from about 17:00) has no status file yet. PR 505's and 506's stale base remain the coordinator's call; PR 508 sits on 506. HEAD-FIRST-AGAINST-P blocked on the cine cell's source. Both queue files close 12-09 23:59; no successor listed yet.
* Changed: nothing; nothing held, nothing marked stalled, no row moved, no status file removed.

## 2026-12-08 17:55 UTC
* Done since 12-07 17:55 (the reset's pause between): PHONE-CARD-COMPLETE with its review (no blocker for sitting 2); HW-ENERGY-PROTOCOL-FIX-REVIEW, SW-ARM-COSTS-REVIEW, WINDOW-SLIDING-ARM-REVIEW, LAB-HOST-DESIGN-FIX and its review, NET-CLIENT-ACTIONS-REVIEW, LAB-HOST-BUILD, NET-CHECK-BUILD, WS-NGINX-443, each with its review; DECODED-STORE-ARMS; V0-SIMPLIFY-SEARCH-CLIENT; LAB-HOST-DEPLOY-KEY, V0-RENEW-FIX, V0-README-FIX, V0-TEST-GAPS, V0-FRONT-DOOR-LEAKS, each with its review (no blocker open; LEAKS-REVIEW fixed its own B1); RELEASE-V0-GATHER-2 (three merges, gate OK); US-PATHS-PROTOCOL.
* `main` still `ab2cc0fb0`; `claude/release-2026-12-03` `1d02a7188`, `-12-04` `abc59e2c7`, `-12-07` `972b5fe3b`: nothing merged into any. `claude/release-v0` `4c45b8e42`: only RELEASE-V0-GATHER-2's merges, each at its reviewed commit. No new PR since 509; PR 490's head moved to `bc30ac817` (the hardware rows' documents).
* Ready for RELEASE-V0-GATHER-3: `claude/v0-renew-fix`, `-readme-fix`, `-test-gaps` (reviews closed, no blocker; based on `77ee2a51e`, the gather merges them onto `4c45b8e42`); V0-FRONT-DOOR-LEAKS's decisions for the owner. PR 509 waits for the owner's word.
* Running: RELEASE-V0-GATHER-2-REVIEW (heartbeat 17:47); VM-SETUP and PHONE-ROUND-SITTING-1 (local). None stalled (LATER-PASS and PR-TIDY, `started` since 11-18, belong to a closed queue).
* Due, unclaimed: DECODED-STORE-ARMS-REVIEW, US-PATHS-PROTOCOL-REVIEW, LAB-HOST-SCRUB-DASHED, V0-TEST-GAPS-CLIENT-2, LAB-HOST-SETUP-KEEP-CHAINS, US-ELEMENT-DESIGN, ELEMENT-READAHEAD, VIEW-DECISION-PAGE, QUEUE-LEAN, TELEMETRY-ONE-STEP-REBASE: more than four workers clear at once.
* At risk: HOST-FIRST-RUN (latest 12-09 06:00) waits on VM-SETUP, which waits for the deploy key added on GitHub (the owner's browser) and the image workflow's run on the release. US-ELEMENT-BUILD (latest 12-08 22:00) needs US-ELEMENT-DESIGN and US-PATHS-PROTOCOL reviewed; the design is unclaimed. Goal-3 rows are past their latest, behind goal 1 by Amendment 27. HEAD-FIRST-AGAINST-P blocked; PR 505's and 506's stale base remain the coordinator's call. Both queue files close 12-09 23:59; no successor listed yet.
* Changed: V0-TEST-GAPS-CLIENT-2 and LAB-HOST-SETUP-KEEP-CHAINS (goal 1, each with its review) moved up the table to just above RELEASE-V0-GATHER-3, which takes both (latest 12-09 22:00). Nothing held, nothing marked stalled, no status file removed.

## 2026-12-08 21:55 UTC
* Done since 17:55: RELEASE-V0-GATHER-2-REVIEW; VM-SETUP (local); HOST-FIRST-RUN, its review (B1, B2) and HOST-FIRST-RUN-FIX with its review (0 of 18 checks failed); HOST-T7-PUBLISH and HOST-EXACT-4434 (exact frame on UDP 4434 painted and checked); LAB-HOST-SCRUB-DASHED, LAB-HOST-SETUP-KEEP-CHAINS, V0-TEST-GAPS-CLIENT-2, US-PATHS-PROTOCOL, US-ELEMENT-DESIGN, each with its review (no blocker open; DESIGN-REVIEW fixed its own B1); RELEASE-V0-GATHER-3 (six merges, gate OK) and its review (no blocker); VIEW-DECISION-PAGE; PHONE-ROUND-SITTING-1 and -2 (local).
* `main` still `ab2cc0fb0`; `claude/release-2026-12-03` `1d02a7188`, `-12-04` `abc59e2c7`, `-12-07` `972b5fe3b`: nothing merged into any. `claude/release-v0` `4c07d34da`: only the two gathers' merges, each at its reviewed commit. No new PR since 509.
* Ready for a next gather, none queued: `claude/v0-test-gaps-client-2` `a12cca33a` and `claude/host-first-run-fix` `cafc29796` (reviews closed, no blocker). PR 509 waits for the owner's word; the view decision page asks the owner whether to build the hardware DBT view.
* Running: US-ELEMENT-BUILD (heartbeat 21:50). None stalled (LATER-PASS and PR-TIDY belong to a closed queue).
* Due, unclaimed: HOST-EXACT-4434-REVIEW, DECODED-STORE-ARMS-REVIEW (owed since 16:50), VIEW-DECISION-PAGE-REVIEW, ELEMENT-READAHEAD, QUEUE-LEAN, PHONE-KIT-FIX, TELEMETRY-ONE-STEP-REBASE, each with its review.
* At risk: US-ELEMENT-BUILD passes its latest (22:00) with steps 3 to 5 left, its review due 12-09 04:00; QUEUE-LEAN (latest 23:00) unclaimed; TELEMETRY-ONE-STEP-REBASE and its review must fit before 12-09 23:59, last in Amendment 27's order. Both queue files close 12-09 23:59; no successor listed yet.
* Changed: nothing; nothing held, nothing marked stalled, no row moved, no status file removed.

## 2026-12-09 01:55 UTC
* Done since 12-08 21:55: US-ELEMENT-BUILD (review fixed its own blocker), ELEMENT-READAHEAD, QUEUE-LEAN, its review (B1, B2) and QUEUE-LEAN-FIX, PHONE-KIT-FIX, PHONE-NEXT-VALUE, PHONE-HOST-CELLS (review fixed its own B1), TRANSPORT-HOST-RESULTS (draft PR 511 into `claude/release-v0`), RELEASE-V0-SUMMARY, each with its review, no blocker open; DECODED-STORE-ARMS-REVIEW, HOST-EXACT-4434-REVIEW, VIEW-DECISION-PAGE-REVIEW; TELEMETRY-ONE-STEP-REBASE; PHONE-ROUND-SITTING-3 (local, cell 5 on `uscine_crc2` and `crc3`).
* `main` still `ab2cc0fb0`; `claude/release-2026-12-03` `1d02a7188`, `-12-04` `abc59e2c7`, `-12-07` `972b5fe3b`: nothing merged into any. `claude/release-v0` `78c0175e9`: one commit since gather 3, RELEASE-V0-SUMMARY's `docs/lines/release.md`, as its brief asks, reviewed. New PR 511 (draft, into the release).
* Ready for a next gather, none queued: `claude/v0-test-gaps-client-2` `a12cca33a` (conflicts with the release in `docs/lines/release.md` only), `claude/host-first-run-fix` `cafc29796`, `claude/transport-host-results` (PR 511), `claude/us-element-play` `9538069d3`, each merging clean; `claude/telemetry-one-step-v0-2` `51bfb03ff` once its review closes (base `4c07d34da`, the release moved by one docs commit, merges clean). PR 509 waits for the owner's word.
* Running: none; nothing stalled (LATER-PASS and PR-TIDY belong to a closed queue).
* Due, unclaimed: TELEMETRY-ONE-STEP-REBASE-REVIEW, QUEUE-LEAN-FIX-REVIEW, VIEW-DECISION-UPDATE (its need met: sitting 3 done), US-ELEMENT-PHONE-CELL, then the 12-09 file's HOST-CEILING, HOST-SERVER-STATS, HOST-LINK-PROFILE, TRANSPORT-HOST-PROGRAM, each with its review.
* At risk: TRANSPORT-HOST-PROGRAM (latest 12-09 08:00) and its review (12:00) are read after both older files' due rows; four workers should reach it by about 03:00. The two older queue files close 12-09 23:59; the 12-09 file is listed after them.
* Changed: nothing; nothing held, nothing marked stalled, no row moved, no status file removed.

## 2026-12-09 03:55 UTC
* Done since 01:55: TELEMETRY-ONE-STEP-REBASE-REVIEW (no blocker); QUEUE-LEAN-FIX-REVIEW, QUEUE-LEAN-FIX-2 and its review (B4 open, the last round: QUEUE-LEAN `blocked` for the owner, no fix row); VIEW-DECISION-UPDATE and its review; US-ELEMENT-PHONE-CELL and its review (fixed its own B1); US-ELEMENT-DEMO-MODES; HOST-CEILING (host lock freed).
* `main` still `ab2cc0fb0`; `claude/release-2026-12-03` `1d02a7188`, `-12-04` `abc59e2c7`, `-12-07` `972b5fe3b`: nothing merged into any. `claude/release-v0` `1eb506963`: one docs commit since 01:55 (`docs/lines/client.md`). No new PR since 511.
* Ready for a next gather, none queued: `claude/host-first-run-fix` `cafc29796`, `claude/transport-host-results` (PR 511), `claude/us-element-play` merge clean; `claude/v0-test-gaps-client-2` conflicts in `docs/lines/release.md` and `claude/telemetry-one-step-v0-2` `51bfb03ff` now conflicts in `docs/lines/client.md` (the release's base moved by `1eb506963`): docs-only, for the gather. PR 509 waits for the owner's word.
* Running: HOST-SERVER-STATS, US-ELEMENT-DEMO-MODES-REVIEW (it reads `us-element-play` at `835ca8337`; the branch moved to `c1e383ac8` by US-ELEMENT-PHONE-CELL-REVIEW's fix). None stalled.
* Due, unclaimed: TRANSPORT-HOST-PROGRAM, HOST-CEILING-REVIEW, HOST-LINK-PROFILE, then the whole client file (21 rows).
* At risk: TRANSPORT-HOST-PROGRAM (latest 08:00, review 12:00) unclaimed. API-V0-GATHER-EARLY (12:00-15:00) needs V0-SIMPLIFY-CLIENT and -SERVER (latest 10:00) and API-V0-D1, VIEWER-REFUSALS, CLIENT-DOC-POINTERS reviewed by 12:00; the client file is read after the 12-09 file's rows, with four workers.
* Changed: TRANSPORT-HOST-PROGRAM and its review moved up to just after HOST-CEILING (its 08:00 latest, the review's 12:00); V0-SIMPLIFY-CLIENT, -SERVER and their reviews moved to the top of the client table (API-V0-GATHER-EARLY at 12:00 depends on them). Nothing held, nothing marked stalled, no status file removed.

## 2026-12-09 05:55 UTC
* Done since 03:55: HOST-SERVER-STATS, its review (fixed its own B1) and HOST-SERVER-STATS-FIX-REVIEW (B1 closed, no blocker); HOST-CEILING-REVIEW (B1), HOST-CEILING-FIX and its review (no blocker); TRANSPORT-HOST-PROGRAM (ranks 1-4 and HOST-ARMS, HOST-TOOLS-GATHER appended), its review (B1) and TRANSPORT-HOST-PROGRAM-FIX; US-ELEMENT-DEMO-MODES-REVIEW (no blocker). HOST-LOCK free since 03:33.
* `main` still `ab2cc0fb0`; `claude/release-2026-12-03` `1d02a7188`, `-12-04` `abc59e2c7`, `-12-07` `972b5fe3b`: nothing merged into any. `claude/release-v0` still `1eb506963`, so no reviewed branch waits on a moved base. No new PR since 511.
* Ready: `claude/host-ceiling` and `claude/host-server-stats` (reviews closed) for HOST-TOOLS-GATHER, with PR 511's branch; `claude/us-element-play`, `claude/host-first-run-fix`, `claude/v0-test-gaps-client-2`, `claude/telemetry-one-step-v0-2` reviewed, no gather queued for them. PR 509 waits for the owner's word.
* Running: none; nothing `started` in the open files (LATER-PASS and PR-TIDY belong to a closed queue).
* Due, unclaimed: TRANSPORT-HOST-PROGRAM-FIX-REVIEW, HOST-LINK-PROFILE, HOST-ARMS (latest 11:00), then the client file's 21 rows, none claimed yet.
* At risk: V0-SIMPLIFY-CLIENT and -SERVER (latest 10:00) and API-V0-D1, VIEWER-REFUSALS, CLIENT-DOC-POINTERS with their reviews before API-V0-GATHER-EARLY (12:00): the client file is read after the 12-09 file's three due rows, four workers, so the earliest claim is about 06:45. HOST-TOOLS-GATHER (12-10 00:00) waits on HOST-ARMS and HOST-LINK-PROFILE and their reviews; the four measuring rows (12-11) on it. QUEUE-LEAN `blocked` for the owner. The two older queue files close 12-09 23:59.
* Changed: nothing; nothing held, nothing marked stalled, no row moved, no status file removed.

## 2026-12-09 07:55 UTC
* Done since 05:55: TRANSPORT-HOST-PROGRAM-FIX-REVIEW; HOST-LINK-PROFILE (draft PR 512 into `claude/release-v0`) and its review (no blocker; M1, M2); HOST-ARMS and its review (no blocker; M1, M2); V0-SIMPLIFY-CLIENT (S1-S3, R7, gate whole green).
* `main` still `ab2cc0fb0`; `claude/release-2026-12-03` `1d02a7188`, `-12-04` `abc59e2c7`, `-12-07` `972b5fe3b`: nothing merged into any. `claude/release-v0` still `1eb506963`; `claude/host-arms`, `-link-profile`, `-server-stats`, `-ceiling` and `v0-simplify-client` all sit on its tip. New PR 512 (draft, into the release).
* Ready: the four host-tool branches and PR 511's for HOST-TOOLS-GATHER (claimed 07:49, its needs met); `claude/us-element-play`, `claude/host-first-run-fix`, `claude/v0-test-gaps-client-2`, `claude/telemetry-one-step-v0-2` reviewed, no gather queued for them. PR 509 waits for the owner's word.
* Running: HOST-TOOLS-GATHER, V0-SIMPLIFY-CLIENT-REVIEW (heartbeat 07:47). None stalled.
* Due, unclaimed: the client file's V0-SIMPLIFY-SERVER (latest 10:00), API-V0-D1, VIEWER-REFUSALS, CLIENT-DOC-POINTERS, API-V0-D2-PROBE, SINGLE-SERIES-PROBE, API-V0-CANDIDATES.
* At risk: API-V0-GATHER-EARLY (12:00-15:00) wants V0-SIMPLIFY-SERVER, API-V0-D1, VIEWER-REFUSALS, CLIENT-DOC-POINTERS reviewed by then, none claimed at 07:55 with four workers; HOST-IW-REAL and the other measuring rows (12-11) wait on HOST-TOOLS-GATHER (12-10 00:00). QUEUE-LEAN `blocked` for the owner. The two older queue files close 12-09 23:59.
* Changed: VIEWER-REFUSALS, CLIENT-DOC-POINTERS and their reviews moved up the client table to just after API-V0-D1-REVIEW, ahead of API-V0-D2-PROBE (latest 12-10), since API-V0-GATHER-EARLY depends on them. Nothing held, nothing marked stalled, no status file removed.

## 2026-12-09 09:55 UTC
* Done since 07:55: HOST-TOOLS-GATHER (four host-tool branches and PRs 511, 512 merged into `claude/release-v0`, deployed with `stats`) and its review (no blocker); V0-SIMPLIFY-CLIENT-REVIEW, V0-SIMPLIFY-SERVER and its review (no blocker each); API-V0-D1; VIEWER-REFUSALS.
* `main` still `ab2cc0fb0`; `claude/release-2026-12-03` `1d02a7188`, `-12-04` `abc59e2c7`, `-12-07` `972b5fe3b`: nothing merged into any. `claude/release-v0` `5ae01d87e` (the gather's merges plus its docs commit). No new PR; PR 509 waits for the owner's word.
* Ready for API-V0-GATHER-EARLY (12:00): `claude/v0-simplify-client` (base `1eb506963`, the release moved since, merges clean) and `claude/v0-simplify-server`, both reviewed; `claude/api-v0-d1` and `claude/viewer-refusals` on the tip, reviews owed. Older reviewed branches unchanged (two docs-only conflicts, as at 03:55).
* Running: HOST-IW-REAL (holds HOST-LOCK, heartbeat 09:43), API-V0-D1-REVIEW (09:42), HOST-ASK-QUEUE (09:47, waiting for the lock). None stalled.
* Due, unclaimed: HOST-CC-POLICER, HOST-OUTAGE (both need the host, one at a time), then VIEWER-REFUSALS-REVIEW, CLIENT-DOC-POINTERS and its review, API-V0-D3-CONFIG, -D2-PROBE, SINGLE-SERIES-PROBE, API-V0-CANDIDATES.
* At risk: API-V0-GATHER-EARLY (12:00-15:00) gets at most V0-SIMPLIFY-*, plus API-V0-D1 and VIEWER-REFUSALS if their reviews close; CLIENT-DOC-POINTERS unclaimed. The 12-09 file's host rows are read first and wait on one lock, so workers may idle on them while client rows wait. QUEUE-LEAN `blocked` for the owner. The two older queue files close 12-09 23:59.
* Changed: nothing; nothing held, nothing marked stalled, no row moved, no status file removed.

## 2026-12-09 11:55 UTC
* Done since 09:55: API-V0-D1-REVIEW, VIEWER-REFUSALS-REVIEW, CLIENT-DOC-POINTERS and its review (no blocker each).
* `main` still `ab2cc0fb0`; `claude/release-2026-12-03` `1d02a7188`, `-12-04` `abc59e2c7`, `-12-07` `972b5fe3b`: nothing merged into any. `claude/release-v0` still `5ae01d87e`. No new PR; PR 509 waits for the owner's word.
* Ready for API-V0-GATHER-EARLY (due 12:00, unclaimed): all five inputs reviewed with no blocker, `claude/v0-simplify-client` `6add0b78d`, `-server` `edb069901` (older bases), `claude/api-v0-d1` `88d9dcf9d`, `claude/viewer-refusals` `5960c0173`, `claude/client-doc-pointers` `c912e4277` (on the tip); each merges clean onto `5ae01d87e`.
* Running: HOST-IW-REAL (holds HOST-LOCK, heartbeat 11:39), HOST-ASK-QUEUE and HOST-CC-POLICER (waiting for the lock), API-V0-D3-CONFIG, API-V0-D2-PROBE. None stalled.
* Due, unclaimed: API-V0-GATHER-EARLY, SINGLE-SERIES-PROBE, API-V0-CANDIDATES (latest 12-10 08:00 to 12:00).
* At risk: HOST-OUTAGE `blocked` since 10:55: the egress helper (`docs/design/lab-host.md` §10) is not installed on the host, a coordinator's one-time change; HOST-ASK-QUEUE's and HOST-CC-POLICER's link-profile forms need it too (latest 12-11 15:00-16:00). Three host rows queue behind one lock. QUEUE-LEAN `blocked` for the owner. The two older queue files close 12-09 23:59.
* Changed: nothing; nothing held, nothing marked stalled, no row moved, no status file removed.

## 2026-12-09 13:55 UTC
* Done since 11:55: HOST-IW-REAL, its review (B1), HOST-IW-REAL-FIX and its review (B1 closed, default not moved: the owner's); HOST-ASK-QUEUE (P kept, provisional: form L not run) and its review (no blocker); API-V0-D3-CONFIG and its review (no blocker); API-V0-D2-PROBE; SINGLE-SERIES-PROBE; API-V0-CANDIDATES (draft PR 513 into the release); API-V0-GATHER-EARLY (five branches into `claude/release-v0`, now `d5ec80742`; the decoders' rebuild refused by Docker Hub, bytes unchanged).
* `main` still `ab2cc0fb0`; `claude/release-2026-12-03` `1d02a7188`, `-12-04` `abc59e2c7`, `-12-07` `972b5fe3b`: nothing merged into any. PR 509 waits for the owner's word; new PR 513 only.
* Ready for API-V0-GATHER (12-10 08:00): `claude/api-v0-d3` `584924c02` (reviewed, carries D1, already in); `claude/api-v0-candidates` once its review closes. For the owner: the probes `claude/api-v0-d2`, `claude/single-series-probe` once reviewed; `claude/host-iw-real`, `claude/host-ask-queue` reviewed, no gather queued for them.
* Running: HOST-CC-POLICER (holds HOST-LOCK, heartbeat 13:38), API-V0-D2-PROBE-REVIEW (13:46), SINGLE-SERIES-PROBE-REVIEW (13:50). None stalled.
* Due, unclaimed: API-V0-CANDIDATES-REVIEW (latest 12-10 20:00), API-V0-GATHER-EARLY-REVIEW (latest 18:00).
* At risk: HOST-OUTAGE `blocked` since 10:55 (the egress helper not on the host, the coordinator's one-time change); HOST-ASK-QUEUE's form L and HOST-CC-POLICER's profile arm need it too. QUEUE-LEAN `blocked` for the owner. The two older queue files close 12-09 23:59.
* Changed: nothing; nothing held, nothing marked stalled, no row moved, no status file removed.

## 2026-12-09 17:55 UTC
* Done since 13:55: API-V0-D2-PROBE-REVIEW (no blocker), SINGLE-SERIES-PROBE-REVIEW (B1 fixed by it), API-V0-CANDIDATES-REVIEW (B1 fixed) and its fix review (B2 open, last round: API-V0-CANDIDATES `blocked` for the owner); API-V0-GATHER-EARLY-REVIEW (no blocker); HOST-CC-POLICER, its review (B1), fix and fix review (closed); ELEMENT-SCROLL-SEARCH; VIEWER-FLOW and its review (merged into `claude/release-v0`, now `5e818c787`); API-V0-D3-LEVERS (`claude/api-v0-d3` `8e56854ea`, on the release's tip).
* `main` still `ab2cc0fb0`; `claude/release-2026-12-03` `1d02a7188`, `-12-04` `abc59e2c7`, `-12-07` `972b5fe3b`: nothing merged into any. Only `claude/release-v0` moved, by the standing yes. PR 509 waits for the owner's word; PR 514 no longer open.
* Ready for API-V0-GATHER (12-10 08:00): `claude/api-v0-d3` once its new review closes; `claude/api-v0-candidates` (PR 513) only on the owner's word on B2. For the owner: the probes `claude/api-v0-d2`, `claude/single-series-probe`; `claude/host-iw-real`, `-ask-queue`, `-cc-policer` reviewed, no gather queued.
* Running: none; nothing stalled (LATER-PASS and PR-TIDY belong to a closed queue).
* Due, unclaimed: API-V0-D3-LEVERS-REVIEW (appended now). The two older files hold only local or held rows.
* At risk: HOST-OUTAGE `blocked` since 10:55 (the egress helper not on the host, the coordinator's one-time change), so HOST-OUTAGE-REVIEW (12-11 18:00) waits. QUEUE-LEAN and API-V0-CANDIDATES `blocked` for the owner. The two older queue files close 12-09 23:59; no newer file names their local rows.
* Changed: API-V0-D3-LEVERS-REVIEW appended (the row's merge resolved code conflicts after D3's review), and it moved with API-V0-D3-LEVERS above API-V0-GATHER, which takes the branch. Nothing held, nothing marked stalled, no status file removed.

## 2026-12-09 21:55 UTC
* Done since 17:55: ELEMENT-CODEC-CPU (`claude/element-codec-cpu` `0c63e4350`, the codec-service pattern fixed and mutated, the view decision corrected in place, gate green); API-V0-D3-LEVERS-REVIEW (no blocker).
* `main` still `ab2cc0fb0`; `claude/release-2026-12-03` `1d02a7188`, `-12-04` `abc59e2c7`, `-12-07` `972b5fe3b`: nothing merged into any. `claude/release-v0` still `5e818c787`. No new PR; PR 509 waits for the owner's word.
* Ready for API-V0-GATHER (12-10 08:00): `claude/api-v0-d3` `8e56854ea`, reviewed, no blocker. `claude/api-v0-candidates` (PR 513) only on the owner's word on B2. For the owner: the probes `claude/api-v0-d2`, `claude/single-series-probe`; `claude/host-iw-real`, `-ask-queue`, `-cc-policer` reviewed, no gather queued.
* Running: none since 18:49; nothing stalled (LATER-PASS and PR-TIDY belong to a closed queue).
* Due, unclaimed: ELEMENT-CODEC-CPU-REVIEW (appended now).
* At risk: HOST-OUTAGE `blocked` since 12-09 10:55 (the egress helper not on the host, the coordinator's one-time change), so HOST-OUTAGE-REVIEW (12-11 18:00) waits. QUEUE-LEAN and API-V0-CANDIDATES `blocked` for the owner. The two older queue files close 12-09 23:59 with only local or held rows.
* Changed: ELEMENT-CODEC-CPU-REVIEW appended beside its row (latest 12-10 06:00; API-V0-GATHER does not wait on it). Nothing held, nothing marked stalled, no row moved, no status file removed.

## 2026-12-10 01:55 UTC
* Done since 21:55: ELEMENT-CODEC-CPU-REVIEW (22:31, no blocker; m1-m4, n1; gate `--quick --no-browser` green on `0c63e4350`).
* `main` still `ab2cc0fb0`; `claude/release-2026-12-03` `1d02a7188`, `-12-04` `abc59e2c7`, `-12-07` `972b5fe3b`: nothing merged into any. `claude/release-v0` still `5e818c787`. No new PR; PR 509 waits for the owner's word.
* Ready for API-V0-GATHER (not before 12-10 08:00; every review above it done): `claude/api-v0-d3` `8e56854ea`, reviewed, no blocker. `claude/api-v0-candidates` (PR 513) only on the owner's word on B2. For the owner: the probes `claude/api-v0-d2`, `claude/single-series-probe`; `claude/host-iw-real`, `-ask-queue`, `-cc-policer`, `claude/element-codec-cpu` reviewed, no gather queued.
* Running: none since 22:31; nothing stalled. HOST-LOCK free since 12-09 14:22. The two older queue files closed 12-09 23:59.
* Due, unclaimed: none until API-V0-GATHER at 08:00.
* At risk: HOST-OUTAGE `blocked` since 12-09 10:55 (the egress helper not on the host, the coordinator's one-time change), so HOST-OUTAGE-REVIEW (12-11 18:00) waits; HOST-OUTAGE's latest is 12-11 16:00. QUEUE-LEAN and API-V0-CANDIDATES `blocked` for the owner.
* Changed: nothing; nothing held, nothing marked stalled, no row moved, no status file removed.

## 2026-12-10 03:55 UTC
* Done since 01:55: none; no commit to the ledger after the last check.
* `main` still `ab2cc0fb0`; `claude/release-2026-12-03` `1d02a7188`, `-12-04` `abc59e2c7`, `-12-07` `972b5fe3b`: nothing merged into any. `claude/release-v0` still `5e818c787`. No new PR; PR 509 waits for the owner's word.
* Ready for API-V0-GATHER (not before 12-10 08:00; every review above it done): `claude/api-v0-d3` `8e56854ea`, reviewed, no blocker, its base `5e818c787` unmoved. `claude/api-v0-candidates` (PR 513) only on the owner's word on B2. For the owner: the probes `claude/api-v0-d2`, `claude/single-series-probe`; `claude/host-iw-real`, `-ask-queue`, `-cc-policer`, `claude/element-codec-cpu` reviewed, no gather queued.
* Running: none; nothing stalled.
* Due, unclaimed: none until API-V0-GATHER at 08:00.
* At risk: HOST-OUTAGE `blocked` since 12-09 10:55 (the egress helper not on the host, the coordinator's one-time change); its latest is 12-11 16:00, HOST-OUTAGE-REVIEW's 12-11 18:00. QUEUE-LEAN and API-V0-CANDIDATES `blocked` for the owner.
* Changed: nothing; nothing held, nothing marked stalled, no row moved, no status file removed.

## 2026-12-10 05:55 UTC
* Done since 03:55: none; no commit to the ledger or to any work branch after the last check.
* `main` still `ab2cc0fb0`; `claude/release-2026-12-03` `1d02a7188`, `-12-04` `abc59e2c7`, `-12-07` `972b5fe3b`: nothing merged into any. `claude/release-v0` still `5e818c787`. No new PR; PR 509 waits for the owner's word.
* Ready for API-V0-GATHER (not before 12-10 08:00; every review above it done): `claude/api-v0-d3` `8e56854ea`, reviewed, no blocker, its base `5e818c787` unmoved. `claude/api-v0-candidates` (PR 513) only on the owner's word on B2. For the owner: the probes `claude/api-v0-d2`, `claude/single-series-probe`; `claude/host-iw-real`, `-ask-queue`, `-cc-policer`, `claude/element-codec-cpu` reviewed, no gather queued.
* Running: none; nothing stalled (LATER-PASS and PR-TIDY belong to a closed queue).
* Due, unclaimed: none until API-V0-GATHER at 08:00.
* At risk: HOST-OUTAGE `blocked` since 12-09 10:55 (the egress helper not on the host, the coordinator's one-time change); its latest is 12-11 16:00, HOST-OUTAGE-REVIEW's 12-11 18:00. QUEUE-LEAN and API-V0-CANDIDATES `blocked` for the owner.
* Changed: nothing; nothing held, nothing marked stalled, no row moved, no status file removed.

## 2026-12-10 07:55 UTC
* Done since 05:55: none; no commit to the ledger or to any work branch, and no PR updated, after the last check.
* `main` still `ab2cc0fb0`; `claude/release-2026-12-03` `1d02a7188`, `-12-04` `abc59e2c7`, `-12-07` `972b5fe3b`: nothing merged into any. `claude/release-v0` still `5e818c787`. No new PR; PR 509 waits for the owner's word.
* Ready for API-V0-GATHER (due 12-10 08:00; every review above it done): `claude/api-v0-d3` `8e56854ea`, reviewed, no blocker, its base `5e818c787` unmoved. `claude/api-v0-candidates` (PR 513) only on the owner's word on B2. For the owner: the probes `claude/api-v0-d2`, `claude/single-series-probe`; `claude/host-iw-real`, `-ask-queue`, `-cc-policer`, `claude/element-codec-cpu` reviewed, no gather queued.
* Running: none; nothing stalled (LATER-PASS and PR-TIDY belong to a closed queue).
* Due, unclaimed: API-V0-GATHER from 08:00.
* At risk: HOST-OUTAGE `blocked` since 12-09 10:55 (the egress helper not on the host, the coordinator's one-time change); its latest is 12-11 16:00, HOST-OUTAGE-REVIEW's 12-11 18:00. QUEUE-LEAN and API-V0-CANDIDATES `blocked` for the owner.
* Changed: nothing; nothing held, nothing marked stalled, no row moved, no status file removed.

## 2026-12-10 09:55 UTC
* Done since 07:55: API-V0-GATHER (08:43): `claude/api-v0-d3` `8e56854ea` merged `--no-ff` into `claude/release-v0` (`13e9682b3`, no conflict), plus `ca06f5d4d` (EARLY-REVIEW m1) and `71a3c6d7e` (line docs); gate green to step 61, the decoders' rebuild through a mirror by digest, bytes equal.
* `main` still `ab2cc0fb0`; `claude/release-2026-12-03` `1d02a7188`, `-12-04` `abc59e2c7`, `-12-07` `972b5fe3b`: nothing merged into any. `claude/release-v0` now `71a3c6d7e` (PR 509's head, waits for the owner's word). No new PR.
* Ready for the next release: `claude/release-v0` at `71a3c6d7e` once API-V0-GATHER-REVIEW finds no blocker. For the owner: PR 513 (`claude/api-v0-candidates`, B2), the probes `claude/api-v0-d2`, `claude/single-series-probe`; `claude/host-iw-real`, `-ask-queue`, `-cc-policer`, `claude/element-codec-cpu` reviewed, no gather queued.
* Running: none since 08:43; nothing stalled. HOST-LOCK free since 12-09 14:22.
* Due, unclaimed: API-V0-GATHER-REVIEW (appended now).
* At risk: HOST-OUTAGE `blocked` since 12-09 10:55 (the egress helper not on the host, the coordinator's one-time change); its latest is 12-11 16:00, HOST-OUTAGE-REVIEW's 12-11 18:00. QUEUE-LEAN and API-V0-CANDIDATES `blocked` for the owner. Both open queue files close 12-11 23:59.
* Changed: API-V0-GATHER-REVIEW appended beside API-V0-GATHER in `docs/queue-client-2026-12-09.md`. Nothing held, nothing marked stalled, no row moved, no status file removed.

## 2026-12-10 11:55 UTC
* Done since 09:55: API-V0-GATHER-REVIEW (10:45, no blocker): the merge `13e9682b3` equal in tree to `claude/api-v0-d3` `8e56854ea`, `ca06f5d4d` and `71a3c6d7e` true against the code; gate steps 1-61 OK on `71a3c6d7e`, step 62 re-run through a mirror (docker.io 429), bytes equal.
* `main` still `ab2cc0fb0`; `claude/release-2026-12-03` `1d02a7188`, `-12-04` `abc59e2c7`, `-12-07` `972b5fe3b`: nothing merged into any. `claude/release-v0` still `71a3c6d7e`. No new PR.
* Ready for the next release: `claude/release-v0` at `71a3c6d7e`, reviewed, no blocker; PR 509 into `main` waits for the owner's word. For the owner: PR 513 (`claude/api-v0-candidates`, B2), the probes `claude/api-v0-d2`, `claude/single-series-probe`; `claude/host-iw-real`, `-ask-queue`, `-cc-policer`, `claude/element-codec-cpu` reviewed, no gather queued.
* Running: none since 10:45; nothing stalled. HOST-LOCK free since 12-09 14:22.
* Due, unclaimed: none; every row of both open queue files is done but HOST-OUTAGE and API-V0-CANDIDATES (both `blocked`).
* At risk: HOST-OUTAGE `blocked` since 12-09 10:55 (the egress helper not on the host, the coordinator's one-time change); its latest is 12-11 16:00, HOST-OUTAGE-REVIEW's 12-11 18:00. QUEUE-LEAN and API-V0-CANDIDATES `blocked` for the owner. Both open queue files close 12-11 23:59.
* Changed: nothing; nothing held, nothing marked stalled, no row moved, no status file removed.

## 2026-12-10 13:55 UTC
* Done since 11:55: H3-ARMS-DESIGN (12:45, the protocol in `claude/h3-arms-design:docs/transport/delivery-prior-art.md` §8.1); H3-ARMS-DESIGN-REVIEW (13:19, blockers B1 the dial in W's fill readings only, B2 the element's HTTP/3 check can pass empty; its fix rows appended); H3-ARMS-DESIGN-FIX (13:41, `0ed646b34`, on `claude/release-v0`'s tip). The owner queued TRANSFER-OPTIONS, QUEUE-LEAN-FIX-3, US-PATHS-SEAM and their reviews (not before 14:00).
* `main` still `ab2cc0fb0`; `claude/release-2026-12-03` `1d02a7188`, `-12-04` `abc59e2c7`, `-12-07` `972b5fe3b`: nothing merged into any. `claude/release-v0` still `71a3c6d7e`. No new PR.
* Ready for the next release: `claude/release-v0` at `71a3c6d7e`, reviewed, no blocker; PR 509 into `main` waits for the owner's word. For the owner: PR 513 (B2), the probes `claude/api-v0-d2`, `claude/single-series-probe`; `claude/host-iw-real`, `-ask-queue`, `-cc-policer`, `claude/element-codec-cpu` reviewed, no gather queued.
* Running: none since 13:41; nothing stalled. HOST-LOCK free since 12-09 14:22.
* Due, unclaimed: H3-ARMS-DESIGN-FIX-REVIEW (latest 12-10 21:00); from 14:00 TRANSFER-OPTIONS, QUEUE-LEAN-FIX-3, US-PATHS-SEAM.
* At risk: the H3 chain (FIX-REVIEW, then BUILD by 12-11 08:00 after TRANSFER-OPTIONS-REVIEW by 06:00, then RUN by 20:00 holding the host): one more blocker anywhere leaves RUN little room before the files close 12-11 23:59. HOST-OUTAGE `blocked` since 12-09 10:55 (the egress helper, the coordinator's one-time change), latest 12-11 16:00. QUEUE-LEAN and API-V0-CANDIDATES `blocked` for the owner.
* Changed: nothing; nothing held, nothing marked stalled, no row moved (TRANSFER-OPTIONS already precedes every row due before it), no status file removed.

## 2026-12-10 21:55 UTC
* Done since 13:55: the H3 chain to H3-HOST-RUN-FIX-REVIEW; TRANSFER-OPTIONS, TRANSFER-ARMS-PLAN, QUEUE-LEAN-FIX-3, RANKED-DEEP-CAUSE (fix loop closed), H3-ASK-FILL-BUILD, TCP-WAYS-BUILD, HOST-OUTAGE, EGRESS-REPLACE-REVIEW, EGRESS-TEST-ONE-RUN, PROFILES-OF-INTEREST (review: B1, fix rows queued), H2-ARM-DESIGN, each with its review; client: US-PATHS-SEAM, MODES-ONE-WINDOW, MESSAGES-REVIEW (fix loops closed), KEEP-WHAT-ARRIVES.
* `main` still `ab2cc0fb0`; `claude/release-2026-12-03` `1d02a7188`, `-12-04` `abc59e2c7`, `-12-07` `972b5fe3b`: nothing merged into any. `claude/release-v0` `95c78e0e9` (EGRESS-REPLACE-REVIEW's merge, as its row says). PR 515 (MODES-ONE-WINDOW) new, into `claude/release-v0`.
* Ready for the next release: `claude/release-v0` at `95c78e0e9`, gate green; PR 509 into `main` waits for the owner's word. Reviewed, not gathered: PR 515, `claude/egress-test-one-run` once reviewed.
* Running: HOST-ASK-QUEUE-L (waiting for HOST-LOCK, held by the local phone sitting, heartbeat 21:32), RANKED-LEVERS (heartbeat 21:42). Nothing stalled.
* At risk: H3-ASK-FILL-RUN `blocked` on C3 (a harness field read as Sa's answer, every W check void): no fix row queued, and it was found by the run, not a review, so the check may not add one; its review waits on it. TCP-WAYS-RUN (latest 12-11 18:00) queues behind HOST-ASK-QUEUE-L (20:00) for the host; H2-ARM-RUN needs RANKED-LEVERS-REVIEW's adoption merged and PROFILES-OF-INTEREST's fix loop. API-V0-CANDIDATES `blocked` for the owner. Both open files close 12-11 23:59.
* Changed: EGRESS-TEST-ONE-RUN-REVIEW appended beside EGRESS-TEST-ONE-RUN (done, unreviewed). Nothing held, nothing marked stalled, no row moved, no status file removed.

## 2026-12-11 21:55 UTC
* Done since 12-10 21:55 (DONE.log): 109 rows, among them RANKED-LEVERS and RANKED-ADOPT, VIEW-DK-DESIGN/-BUILD, DECODE-FAIL-RANKED, TCP-WAYS-RUN, HOST-OUTAGE-LONG, READ-AHEAD-O1, LINK-CEILING, BBR-COST, DK-SIMPLIFY, DK-ONE-KIND, FILL-GAP-SPLIT, H3-OUTAGE, BBR-CUBIC-RANDOM, IMAGES-DEV-PROD-BUILD, US-GROUP-ONE-BYTES, PHONE-ROUND-SITTING-RANKED, TCP-IDLE-CHECK, BBR-RATE-SAMPLE, KEEP-ARRIVALS-SHELVE, each with its review and fix loop closed; H2-ARM-RUN done 21:32, HOST-LOCK free.
* `main` still `ab2cc0fb0`; `claude/release-2026-12-03` `1d02a7188`, `-12-04` `abc59e2c7`, `-12-07` `972b5fe3b`: nothing merged into any. `claude/release-v0` `28de81a82`; PR 509 into `main` a draft, waiting for the owner's word.
* Ready for the next release: `claude/release-v0` at `28de81a82`, every merge into it by a reviewed row. PR 519 (LINK-CEILING) reviewed, no blocker, no gather row; PR 515 and 513 as before.
* Due now, unclaimed (DONE.log's push should fire worker D): H2-ARM-RUN-REVIEW, H2-ARM-EXT (holds the host), then BBR-HOST-THREE, TCP-IDLE-ADOPT behind it.
* At risk: ELEMENT-LAYOUT-BUILD `blocked` only on its draft PR (the worker had no tool to open it; branch `c4e7513fc`, body in its directory); its base moved 4 commits and now conflicts with `claude/release-v0` in `deploy/web-files_test.sh`; the goal-3 chain (US-MP4-H3-BUILD, US-ELEMENT-BENCH, latest 12-14) waits on it and runs past the file's close 12-13 23:59. BBR-RATE-CAP-BUILD `blocked` for the coordinator's re-aim (option 3 or the cap at g = 2 with the jitter cell), latest 12-12 20:00. SMALL-XFER-CAUSE `blocked` on the host queue (steps A, C after H2-ARM-EXT), latest 12-13 06:00. API-V0-CANDIDATES `blocked` for the owner. H3-ASK-FILL-RUN `blocked` (superseded by H3-ASK-FILL-RERUN, done).
* Changed: nothing; no row started without a heartbeat, so none marked stalled; no review or fix row missing; nothing held, no row moved, no status file removed.
