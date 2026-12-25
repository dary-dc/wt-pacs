# Open PRs 400 to 599: is anything finished parked and forgotten?

OPEN-PRS-NOTHING-LOST-2, 2026-12-25. The 49 PRs open at 13:20 UTC numbered 400 to 599, read by the GitHub REST API.

**Method.** As OPEN-PRS-NOTHING-LOST-1: each PR's own diff (merge-base with its base, to its head) compared file by file
with `claude/release-v0` at `2b7610d05` and PR 854's head (`claude/release-gather-7`) at `7a6c9b467`: the same blob, else
the share of its added lines found in that file (`content-by-file.json`, `content-by-pr.txt`, made by `cmp.py` and
`sum2.py` here, copied from OPEN-PRS-NOTHING-LOST-1); ancestry of the head checked as well. Review from the status files
whose Result names the PR or its branch; gate from the head's check runs (`gh api .../check-runs`). Each verdict then read
against the line docs' §PRs on `claude/release-v0`, `docs/lines/coordination.md` §PRs (12-16), and the phone pages
(`PHONE-OWED-CELLS/page.md`, `PHONE-SITTING-3-SHEET/page.md`).
*Limits:* the line share is a text match (a line moved or reworded later counts as missing, so "in release by content"
means every file is there or mostly there and the line docs say so); `docs/queue/` and `docs/lines/` left out of the
comparison; a "waits" verdict cites the decision as the ledger names it, not the owner asked again. Eight PRs whose head is
not an ancestor of the release (411, 414, 495, 496, 498 to 501) are in it by content: their branches were merged at the release
dates and the lines that differ are later edits.

Counts: 22 in release (14 by ancestry, 8 by content and the line docs), 1 in 854, 2 overtaken, 2 not adopted, 8 wait on a
named decision or a phone sitting, 6 studies whose page is not in the release's `docs/`, 7 studies or lab rigs kept on
their branches, 1 forgotten: 49.

## Forgotten: finished and reviewed, in no batch

| PR | what it gives | review; gate | verdict | next step | gain |
| --- | --- | --- | --- | --- | --- |
| 480 | Phone cell M17: the same 16 slices decoded lossless and lossy HTJ2K, timed, one button in the device kit | done PHONE-BUILD-M17-REVIEW, no blocker (12-05); gate: CI green, a later run cancelled | forgotten: "merges after PR 450" (merged 12-05), never merged; not on `claude/phone-run-2`; neither phone page (owed cells, sitting 3) names it, though `docs/phone-rows/next-round.md` §M17 still does | the phone list's owner adds it to a sitting or drops it | n |

No row appended: 480 is a lab cell, and a reader gains nothing from it until a phone runs it; the brief appends only for a
change with a clear gain.

## Something a reader would gain, waiting on a named decision or sitting

None of these is on `TO-DECIDE-12-24.md`'s page; each waits on a word the ledger gave the owner before 12-17.

| PR | what it gives | review; gate | verdict | next step | gain |
| --- | --- | --- | --- | --- | --- |
| 522 | `tcp_slow_start_after_idle` 0 in the deploy: a WebSocket-fallback reader's ask after 5 s of quiet went from about 6.4× WebTransport's time to 1.6–2.4× (two clean runner runs, inside the placebo's wobble: "not decided") | done TCP-IDLE-ADOPT-REVIEW, no blocker; gate: none | waits: "the owner's call on the setting (recommended adopt, cheap to undo, risk unmeasured)" (coordination §PRs 12-16; `release.md` §Open); the PR now carries the evidence only, the line came out by its rule | put it on the next decision page; its evidence page `tcp-restart-after-idle.md` is not in the release | y |
| 506 | The picture's bottom edge no longer gains or loses a row of pixels when it runs through a pixel's centre (16 of 40 edge cells wrong at the parent, all right after) | done PAINT-EDGE-ROW-REVIEW, no blocker in the code; gate: CI green | waits: decided by the owner 12-15 "a known limit only"; a GPU run on a local machine and the coordinator's word on F1 owed | none until after the release (coordination §PRs) | y |
| 508 | The same edge by drawing the quad on whole pixels, no scissor (stacked on 506) | done SNAPPED-QUAD-REVIEW, no blocker; gate: none | waits: as 506, "a known limit for the release (12-15); low priority after it" | with 506 | y |
| 489 | Cell 1 from static HTTPS: the decoder count on a phone (R135) | done MIDDLE-PHONE-BENCH-FIX-3-REVIEW; gate: none | waits: phone sitting D, which names `c73669770` | run in sitting D | y |
| 490 | Hardware decode on one screen (`hardware.md` §On one screen, §19) and the phone's probe | done HARDWARE-TABLE-FIX-REVIEW, no blocker; gate: CI green | waits: sitting D names `bc30ac817`; "draft into `main`; the owner's word" (`codecs.md` §PRs) | run in sitting D; then its page into the release's `docs/` | n |

## Every PR

| PR | what it gives | review; gate | verdict | next step | gain |
| --- | --- | --- | --- | --- | --- |
| 400 | The phone round's one-press runner (round.py, the viewer's `?round=` hook) | done RUNNER-AUTO-FIX-REVIEW; gate: none | kept on its branch: an ancestor of `claude/phone-run-2`; not in the release (`client.md` §PRs: "the owner's 11-14 to 16 decisions; none in the release") | none; close with the owner's inventory call | n |
| 401 | Stage A, client line: 62 branches merged | done MERGE-A-REVIEW-CLIENT, no blocker; gate: none | overtaken: the unification by merges (PR 402 into `main`) | close | n |
| 403 | The transport stacks compared (lab GET arms, H3/H2/WT) | done TRANSPORT-RUN, TRANSPORT-AD-RERUN; gate: none | study kept on its branch; `transport.md` §PRs: "PRs 391, 403, 473: merge or close"; decision page not written | owner: close; the results are in `docs/transport/evidence/stacks.md` | n |
| 404 | `docs/agents/`: the rules every agent follows, in three files | done AGENTS-DOCS-REVIEW, no blocker; gate: none | waits: "the owner's inventory call" (coordination §PRs 12-16); `CLAUDE.md` §Agents kept the rules instead | owner: close or merge | n |
| 405 | Decision pages, "do not merge" (19 pages; exact-frame-layout) | done DECISIONS-OPEN and its pages; gate: none | study kept on its branch; `codecs.md` cites `claude/reviews-2026-11-28:docs/decisions/exact-frame-layout.md` | none | n |
| 406 | The delivery comparison's rigs (lab/delivery) | done DELIVERY-BUILD-FIX-REVIEW; gate: none | kept on its branch: "outside the release ... the owner's" (`release.md` §PRs) | owner: close | n |
| 408 | HTJ2K stage 3: arm D+T1 and its mutant | done HTJ2K-A1-BUILD-REVIEW, HTJ2K-A1-REVIEW; gate: none | study kept on its branch (`codecs.md` §PRs) | none | n |
| 409 | Phone run 2026-11-21, "do not merge" (raw rows) | rows only; gate: none | kept on its branch, carried by `claude/phone-run-2` | none | n |
| 411 | The frame clock's arms, page, driver removed | done UNIFIED-REMOVALS-REVIEW, no blocker; gate: none | in release by content (code 10/10; merged by RELEASE-REMOVALS at `6dea48491`) | close (the owner's) | n |
| 412 | `handoff/` removed | done UNIFIED-REMOVALS-REVIEW; gate: none | in release: ancestor | close (the owner's) | n |
| 414 | A device model and the 11-21 phone bands | done DEVICE-THEORY-FIX-REVIEW; gate: none | in release: `device-model.md` the same blob (DOCS-SYNC-1120) | close | n |
| 420 | What the optimal-quality view may claim with no reader study (VL criterion; option A) | done VL-CRITERION-FIX-REVIEW, VL-PAGE; gate: none | study, page not in the release: `docs/av1/vl-criterion.md` absent, cited by branch from `exact-unasked.md` | bring the page into `docs/av1/` with the next docs gather | n |
| 424 | The five lab crates in a workspace of their own | done UNIFIED-BUILDS-REVIEW; gate: none | in release: ancestor | close (the owner's) | n |
| 436 | The round's last batch under Chrome's 64 KiB keepalive quota (lab beacon) | done BEACON-LOSS-REVIEW, no blocker; gate: none | kept on its branch: merged into `claude/phone-run-2` by PHONE-ROUND-2-PREP | none | n |
| 438 | A refused frame withheld, the view cleared; a lost ask asked once more | done FAILED-FRAME-WITHHELD-FIX-2-REVIEW; gate: none | in release: ancestor (RELEASE-FIX-438) | close | n |
| 473 | Asks first: every frame on its own stream | done RELEASE-ASKS-FIRST-FIX-REVIEW; gate: CI green | in release: ancestor; "held by its rule" (T3) | close (the owner's) | n |
| 480 | Phone cell M17, lossy against lossless HTJ2K | done PHONE-BUILD-M17-REVIEW; gate: CI green | forgotten (above) | the phone list's owner | n |
| 481 | The window live: `?strip=1` | done WINDOW-STRIP-FIX-REVIEW; gate: CI green | in release: ancestor | close | n |
| 482 | `docs/reviews/pr-450.md`: PR 450 read for the merge | done PR-450-READ-REVIEW, no blocker; gate: CI green | overtaken: PR 450 merged into `main` | close | n |
| 483 | The visit report, sent by the user's choice | done VISIT-REPORT-FIX-REVIEW; gate: CI green | in release: ancestor (later reshaped; reports now in D4) | close | n |
| 484 | A slice asked lossless stays lossless | done LOSSLESS-STAYS-REVIEW, no blocker; gate: CI green | in release: ancestor | close | n |
| 489 | Cell 1 from static HTTPS (decoder count on a phone) | done MIDDLE-PHONE-BENCH-FIX-3-REVIEW; gate: none | waits: sitting D (above) | sitting D | y |
| 490 | Hardware decode on one screen | done HARDWARE-TABLE-FIX-REVIEW; gate: CI green | waits: sitting D; the owner's word (above) | sitting D | n |
| 495 | A frame checked false is withheld, never painted | done EXACT-FAILED-BLOCKED-REVIEW, no blocker; gate: none | in release by content (code 5 of 6 files the same; coordination §PRs "in the release") | close with the owner's yes | n |
| 496 | Native path off by default: `wt-pacs/1` behind `--raw-quic` | done NATIVE-OFF-REVIEW; gate: none | in release by content (code 4/4) | close with the owner's yes | n |
| 497 | `docs/design/modes.md`: one mode, stated, pre-registered and run (on demand beats the default in three cells: removal not proposed) | done MODES-ONE-WINDOW-REVIEW, MODES-ONE-RUN; gate: CI green | study, page not in the release: `docs/design/modes.md` absent, cited from `keep-ahead-depth.md` and `codecs.md` | bring the page in with the next docs gather; owner's into `main` | n |
| 498 | No plain-HTTP page beside 443; HSTS on 443 | done DEPLOY-PLAIN-HTTP-REVIEW, no blocker; gate: none | in release by content (coordination §PRs) | close with the owner's yes | n |
| 499 | Both wires admit a page's Origin only from the dialled host | done ENDPOINT-ORIGIN-FIX-REVIEW, no blocker; gate: none | in release by content (code 9 of 10 files) | close with the owner's yes | n |
| 500 | Certificate renewal by a hook, one restart | done CERT-RENEWAL-FIX (review loop closed); gate: none | in release by content (code 9 of 11 files) | close with the owner's yes | n |
| 501 | The admission bound: sessions in all and per address | done ENDPOINT-ADMISSION-FIX-REVIEW, no blocker; gate: none | in release by content (code 10 of 11 files) | close with the owner's yes | n |
| 502 | Code under a build key: a page reopened after a deploy runs fresh modules | done CODE-FRESH-FIX-REVIEW; gate: none | not adopted: "dropped by the owner 12-15" (coordination §PRs; `client.md` "out of V0") | close (the owner's) | y |
| 503 | M-R2 measured: rsync's `-z` leaves the file list uncompressed | done PACS-SYNC-MR2-REVIEW, no blocker; gate: CI green | study, page not in the release: `docs/ingest/rsync-updates.md` lacks its section; rows on the branch | bring the section with the next docs gather; owner's into `main` | n |
| 505 | WebTransport status, layer by layer, sources verified 12-06 | done WT-STATUS-REVIEW; gate: CI green | study, page not in the release: `docs/transport/evidence/webtransport-status.md` absent, no citation | bring it into `docs/transport/evidence/` (re-check its Safari rows first: D2) | n |
| 506 | The picture edge on a pixel centre | done PAINT-EDGE-ROW-REVIEW; gate: CI green | waits: known limit (the owner, 12-15) (above) | after the release | y |
| 507 | Connection migration: what the vendors and standards say | done (MIGRATION-* rows); gate: CI green | in release: ancestor | close | n |
| 508 | The quad on whole pixels | done SNAPPED-QUAD-REVIEW; gate: none | waits: as 506 | with 506 | y |
| 513 | `api-v0.md`: four naming candidates from the owner's reading | done API-V0-CANDIDATES-FIX-REVIEW: B2 open; gate: none | waits: B2 "is the owner's: accept with a line or one more fix round" (API-V0-GATHER, 12-10); left out of the release | put it on the next decision page, or close | n |
| 519 | LINK-CEILING: the floor of each timed metric per link | done LINK-CEILING-FIX-REVIEW, no blocker; gate: none | study, page not in the release: `docs/transport/link-ceiling.md` absent, cited by branch (`708615b98`) from `one-downloader.md` | bring the page into `docs/transport/evidence/` | n |
| 522 | `tcp_slow_start_after_idle` 0, measured | done TCP-IDLE-ADOPT-REVIEW, no blocker; gate: none | waits: the owner's call (above) | next decision page | y |
| 524 | Why a press during the fill waits behind it (theory) | done EXACT-BEHIND-FILL-FIX-2-REVIEW; gate: CI green | study, page not in the release: `docs/design/exact-behind-fill.md` absent, cited by name from `one-downloader.md` (a link the release cannot resolve) | bring the page in beside `one-downloader.md` | n |
| 526 | The ultrasound element bench | done US-ELEMENT-BENCH-FIX-REVIEW, no blocker; gate: none | not adopted: element playback shelved (the owner, 12-15), kept on its branch (`codecs.md`) | none | n |
| 570 | Telemetry ADR §9: keeping every report (design) | done REPORT-STORAGE-DESIGN-FIX, review done; gate: none | waits: "the owner reads it first" (REPORT-STORAGE-DESIGN-REVIEW) | owner reads ADR §9 | n |
| 576 | `network-change.md`: what a network change costs | done NETWORK-CHANGE-THEORY-FIX-REVIEW; gate: none | in release: ancestor | close | n |
| 577 | Connection migration by platform | done MIGRATION-BY-PLATFORM-FIX; gate: none | in release: ancestor | close | n |
| 578 | The release into `main` by a reviewed PR (design) | done MAIN-BY-PR-DESIGN-FIX-REVIEW; gate: none | in 854: ancestor of `claude/release-gather-7` | with 854 | n |
| 579 | `migration-mechanics.md` | done MIGRATION-MECHANICS-REVIEW, MIGRATION-IN-FLIGHT-FIX-REVIEW; gate: none | in release: ancestor | close | n |
| 581 | The app shell's two unknowns | done APP-SHELL-PROBE-THEORY-FIX-2-REVIEW; gate: none | in release: ancestor | close | n |
| 586 | The phone's cells with S: the fetch arm, S's phone mode | done H3-PHONE-CELL-BUILD-FIX-REVIEW; gate: none | in release: ancestor (via LAB-TOOLS-GATHER, PR 601) | close | n |
| 590 | Phone driver for the split page | done PHONE-SPLIT-DRIVER-FIX-REVIEW; gate: none | in release: ancestor | close | n |

## For the owner

Nothing a reader would feel has been lost in PRs 400 to 599. Most are older pieces already in the release (some by a
different merge than their own PR, so GitHub still shows them open), studies kept on their branches, or work you already
dropped or shelved (the fresh-modules key, the ultrasound element). One finished lab tool, the phone cell that compares
lossy and lossless HTJ2K (480), was reviewed on 12-05 and then missed by both phone pages; it only matters when a phone
runs it. Two decisions from before 12-17 are no longer on your decision page: the TCP setting that speeds up the
WebSocket fallback after a pause (522; recommended adopt, cheap to undo) and the naming candidates' last blocker (513).
The picture-edge fix (506, 508) is the known limit you chose on 12-15. Eight study pages (the link floor, why a press
waits behind the fill, one mode, WebTransport's status, the TCP idle evidence, M-R2, the VL criterion, hardware on one
screen) live only on their branches, though the release's docs cite four of them; a docs gather could bring them in.
