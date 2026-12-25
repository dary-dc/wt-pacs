# Open PRs below 400: is anything finished parked and forgotten?

OPEN-PRS-NOTHING-LOST-3, 2026-12-25. The 73 PRs numbered below 400 open at 13:20 UTC (of 275 open), read by the GitHub REST API.

**Method.** `claude/release-v0`'s history does not hold these PRs' commits: no PR head is an ancestor of it, and no head commit's
subject and author time is in its log, so ancestry says nothing here and only content was compared. Each PR's own diff
(merge-base with its base, to its head) was compared with `claude/release-v0` at `2b7610d05` and PR 854's head
(`claude/release-gather-7`) at `7a6c9b467` two ways: file by file at the same path (`cmp.py`, `sum2.py`, `sum.txt`,
`content-by-file.json`), and each added line of 25 characters or more looked up anywhere in either tree (`anywhere.py`,
`anywhere.txt`: "n% of its lines"). PR 854 adds nothing to any of these 73 beyond the release. Where a share was low, the missing
files were read, the release grepped for the behaviour, and for three PRs each commit's lines looked up (`percommit.py`).
Review and gate: status files whose `outputs:` name the branch, the release's line docs (`docs/lines/plan.md`, `viewer.md`,
`client.md`, `codecs.md`, `proposals.md`, `release.md`, `transport.md`), and the head's check runs (`checks.txt`).
*Limits:* the line share is a text match, so a line reworded since counts as missing (most product files were rewritten after
November, so 60–90 % is the usual mark of absorbed work); `docs/queue/` and `docs/lines/` are left out; a "waits" cites the
decision as the ledger or a line doc names it, not the owner asked again.

Counts (§Every PR): 43 in release (15 of them rewritten since), 8 not adopted, 3 notes "not to merge", 6 waits, 5 replaced, 4 study
kept on its branch, 3 study whose page belongs in the release's `docs/`, 1 line doc only, 0 forgotten.

## Forgotten: finished and reviewed, in no batch

None. Every product change below 400 that the reviews passed is in the release, rewritten since: the signed-sample decode rule
(#337, #345: `client/decode/av1-frame.js:31-32`, `client/native/src/decode.rs:117`), a frame decoded once when a fill and an ask
cross (#349: `client/transport/downloader.js:315-316`), the late decode deadline on a stopped page (#376, 96 %), and the lost
exact ask asked again once a second later (#378: `client/README.md:388-390` names "the five *exact ask* tests of #378").

## Studies whose results the release cites but does not hold

The release's documents point at these pages by branch (`claude/<branch>:<path>`); the pages, or their later sections, are not in
its `docs/`. No reader gains code from them; the release's own record of what was measured is short of them.

| PR | what it gives | review; gate | verdict | next step | gain |
| --- | --- | --- | --- | --- | --- |
| 397 | Decode options on a phone's browser: 13 pages (`docs/decode/mobile/` README, route-policy, hw-inverted, htj2k-lossy, htj2k-preview, av1-hardware-unchecked, av1-chips, av1-software, htj2k-software, gpu-compute-decode, content-crop, other-codecs, new-options) | MOBILE-DECODE-COMPARE-FIX-REVIEW, ROUTE-POLICY-REVIEW no blocker; MOBILE-DECODE-REJUDGE done; CI none | study, page belongs in `docs/`: 3 % of its lines in the release; only `device-model.md` is there; `docs/client/design.md` cites the branch 11 times (lines 110–113, 259–272); phones are the first platform (12-24) | gather the 13 pages into `docs/decode/mobile/`, links checked | n |
| 388 | The reports' second run (REPORT-RUN-2, 11-21/22: D5a, D5b, L, Lbusy void, C, Y, R, D6 on Chromium; Firefox not run) and its verdict (REPORT-VERDICT-2: as written no carrier passes; rule 3 a tie; NGINX passes at 100/s, RECEIVER behind nginx misses) | REPORT-VERDICT-2 done, every number recomputed; CI none | study, page belongs in `docs/`: the release's `docs/client/evidence/report-plan.md` stops at the first run's §Verdict review; 14 commits `d0bbbb10b`..`948e79b47` (§7.9, §Results 2, §Verdict review 2) found 0–3 % each; `design.md` line 296 still says "run 2026-11-16 to 18 … provisional" | add §7.9, §Results 2, §Verdict review 2 to the release's page; move design.md's line | n |
| 389 | The 8-bit rounding after the decode (DEPTH8-ROUNDING, 11-17, measured: today's view rounded to 8 bits misses the noise rule on 19 of 19 DBT volumes; Q 1–3 rungs lower meets it at 1.17–1.83× the bytes) | no review row found; CI none | study, page belongs in `docs/`: the release's `docs/av1/depth-cut-8.md` has §1–9, not §10; `lab/av1/depth8/rounding.py` and its rows absent (76 % of the PR's lines) | add §10 and its rows; a review row first, none is on record | n |

## Waiting on a named decision

| PR | what it gives | review; gate | verdict | next step | gain |
| --- | --- | --- | --- | --- | --- |
| 368 | Every optimal-quality frame checked as coded (label integrity, coding error), behind a switch, off | OQ-INTEGRITY-FIXES-REVIEW no blocker (F1 minor: a drag on a refused frame throws); CI none | waits: the owner's (codecs.md "Taking #368 and its open choices": block or paint, the mask); 5 % in the release | owner: take it or not; a phone row first | y |
| 255 | The viewer line (requirements, 1:1 mode) | CI green | waits: paused by the owner 2026-10-30 (viewer.md "open, paused"); 74 %, `docs/viewer/requirements.md` absent | owner: resume or close | n |
| 297 | A seam for our painter inside Cornerstone3D | CI none | waits: viewer paused (plan.md "keep, parked", U18); 16 % | with #255 | n |
| 300 | The seam on our real core, option B's costs | CI none | waits: as #297; 13 %, `docs/viewer/integration.md` absent | with #255 | n |
| 193 | The viewer product's requirements | CI gate red | waits: the viewer's pause; plan.md "close" (U18); 4 % | with #255 | n |
| 394 | The cache arms' rig (ring, seam, rules, floor) | CACHE-BUILD-REVIEW, CACHE-FIX-2-REVIEW; CI none | study, kept on its branch: the release keeps lab rigs out, `cache-plan.md` cites it; client.md "the owner's 11-14 to 16 decisions" | owner | n |
| 395 | The reports' rig (beacon, keepalive, session, receivers) | REPORT-BUILD-FIX-REVIEW, REPORT-CELLS-FIX-REVIEW; CI none | study, kept on its branch: design.md line 299 "the rig #395"; the owner's (client.md) | owner, with #388 | n |
| 332 | The noise ratio as a visually-lossless criterion | CI none | in release (100 %); plan.md "keep: a protocol not yet run" (codecs.md §Owed runs) | the run, or close | n |

## Every PR

| PR | what it gives | review; gate | verdict | next step | gain |
| --- | --- | --- | --- | --- | --- |
| 37 | Pre-rebuild history: the initial-window experiment and the old tree (1 538 commits) | CI none | not adopted: "do not merge"; plan.md "close; archive" (U12, O12); 85 %, the rest old lab rows and rigs | owner: close | n |
| 39 | Asks first under a 6 MiB send window (proposal) | CI none | not adopted: "do not merge"; plan.md close (U12); 0 of 15 lines | close | n |
| 40 | cubic-classify as the default controller (proposal) | CI none | not adopted: as #39; 1 of 12 | close | n |
| 96 | One queue with the send window as product (row 276) | CI green | replaced: plan.md close (U12); the planner and dispatch rewritten since (27 %) | close | n |
| 193 | Viewer requirements | CI red | waits (above) | with #255 | n |
| 205 | Day summary 10-27 | CI green | a note "not to merge" (plan.md U15) | close | n |
| 214 | Viewer architecture spike (throwaway) | CI none | study, kept on its branch: plan.md "close; archive" (U15) | close | n |
| 215 | A 1:1 mode on the old page viewer | CI none | not adopted: viewer.md "conflicts with the tip"; plan.md close (U18); 89 % (docs), the check page absent | close | n |
| 217 | Merge order 10-28 | CI green | a note "not to merge" | close | n |
| 255 | Viewer line | CI green | waits (above) | owner | n |
| 257 | Blockers 10-29 | CI green | a note "not to merge" | close | n |
| 265 | Experiment 2 run (waitAhead) | CI none | study, kept on its branch: its rows (`lab/viewer/rows-wait-ahead*.jsonl`) not in the release; plan.md "close; archive after M3" (U4); 58 % | close | n |
| 297 | Seam in Cornerstone3D | CI none | waits (above) | with #255 | n |
| 300 | Seam on our core | CI none | waits (above) | with #255 | n |
| 303 | onePass AV1 merge ported to core | CI none | not adopted: plan.md "lacks mainbase's signed 8-bit range fix" (U21, M3); the release has the fix, not onePass | close | n |
| 309 | Reduced-depth preview painted at its own depth | CI green | not adopted: plan.md archive (U11), kept out of unified-codecs (M6); 95 % of lines are its rows, its lab page absent | close | n |
| 327 | Optimal-quality review fixes (pairing checks the source) | CI none | in release, rewritten: plan.md "close as carried" (D5); the source check is `sourceFingerprint` (#364, `client/viewer/dial-link.js:12`); 41 % | close | n |
| 328 | Depth cut: a D > 10 series' optimal quality at 10 bits | CI none | in release, rewritten: plan.md "close as carried" (D5); 60 % | close | n |
| 330 | README: the viewer on an Android phone over USB | CI none | in release: 92 % | close | n |
| 332 | Noise ratio | CI none | waits (above) | the run | n |
| 336 | The image's workspace stage copies client/native | CI none | in release: 1 of 1 | close | n |
| 337 | Signed 8-bit payload off centre decodes as 9 bits | CI none | in release: the rule as #345 corrected it, `av1-frame.js:31-32` | close | n |
| 343 | README: the phone section serves a pair | CI none | in release: 96 % | close | n |
| 344 | README (phone): Build number path per maker | CI none | in release: 100 % | close | n |
| 345 | Signed under 8 bits past offset 128 decodes as two bytes | CI none | in release: `fitsInt8`, `decode.rs:117` | close | n |
| 346 | The optimal-quality demo end to end, headless | CI none | in release, rewritten: 66 %, demo-check and README since rewritten | close | n |
| 347 | Line doc: the demo run end to end | CI none | line doc only, nothing to compare | close | n |
| 348 | Four tests the depth cut's mutants asked for | CI none | in release, rewritten: 71 % | close | n |
| 349 | A frame asked during a fill decoded once | DOUBLE-DECODE done; CI none | in release: `downloader.js:315-316` | close | n |
| 351 | core-next: the demo's path into core | CI green | in release, rewritten: 69 %; release.md "every branch in the release"; `lab/av1/decode/breakdown` absent (cited only in `docs/av1/audit-decode.md`, `top-first.md`) | close | n |
| 352 | Groups: settings amendment, pre-registered | CI none | in release: 100 % | close | n |
| 353 | core-next fixes (signed 8-bit painted, web image module) | CI none | in release, rewritten: 74 % | close | n |
| 354 | Demo end to end from a fresh clone | CI none | in release, rewritten: 74 % | close | n |
| 355 | demo-fixes-0 | CI green | in release, rewritten: 69 % (as #351) | close | n |
| 356 | client/README: optimal quality for a presenter | CI none | in release, rewritten: 67 %; codecs.md "stale drafts whose branches the release carries" | close | n |
| 359 | Phone run protocol, pre-registered (devices §7) | CI none | in release: 100 % (821 of 824 lines) | close | n |
| 360 | The phone demo from a laptop without installs | CI none | in release: 84 % | close | n |
| 361 | demo-check: `--view` page or worker | CI none | in release: 88 % | close | n |
| 362 | demo-check: lossless checked against its paint | CI none | in release: 91 % | close | n |
| 363 | Demo fixes, round 1 | CI red (gate, deploy) | in release, rewritten: 70 % (as #351) | close | n |
| 364 | sourceFingerprint written by every ingest | CI none | in release: 79 %, `dial-link.js:12` | close | n |
| 365 | DEMO-UX: label, status line, slider, show list | CI none | in release, rewritten: 85 % | close | n |
| 367 | Demo tip into `claude/core` | CI green | replaced by #509 (the release into `main`, merged 12-17); 86 % | close | n |
| 368 | Optimal-quality frame checked as coded | no blocker; CI none | waits (above) | owner | y |
| 369 | Phone run tooling (image revision, telemetry image) | CI none | not adopted: client.md "a proposal kept out of the unified branch"; 79 % | close | n |
| 370 | Client load report, sampled, off | TELEMETRY-CLIENT done; CI none | replaced: client.md "superseded by the visit's" report; 59 % | close | n |
| 372 | The room's network check on arrival (demo) | DEMO-NETWORK done; CI none | not adopted: MERGE-INVENTORY-2 M6 "not-merged"; 3 % | close | n |
| 373 | Audit protocols B0, B, A, C measured | CI none | in release: 93 % | close | n |
| 374 | NAMES-1 renames on the demo tip | CI none | in release, rewritten: 72 % (renames not checked one by one) | close | n |
| 375 | CLEAN-2: what CLEAN-PRODUCT left | CI none | in release: 82 %; proposals.md "carried by claude/unified" | close | n |
| 376 | A decode deadline late on a stopped page given again | HIDDEN-PAGE-DECODE, PHONE-FIX-REVIEW; CI none | in release: 96 % | close | n |
| 377 | Beacon records visibility, freezes, resumes | CI none | in release: 100 % | close | n |
| 378 | A lost exact ask asked again | PHONE-FIX-378-REVIEW, FIX-378-DIAL-REVIEW no blocker; CI none | in release, rewritten (14 % of lines; the behaviour and its tests there, `client/README.md:388-390`) | close | n |
| 379 | Codecs line's unified branch | CI green | in release: 94 % | close | n |
| 380 | Unified server line | CI none | in release: 100 % | close | n |
| 381 | unified-pacs: the six missed commits | CI none | in release: 90 % | close | n |
| 382 | Client line's unified branch | CI green | in release, rewritten: 87 % | close | n |
| 384 | docs/client: one home | CI none | in release: 98 % | close | n |
| 385 | The cache's plan | CI none | in release: 99 % | close | n |
| 386 | The reader's link profiles | CI none | in release: 99 % | close | n |
| 387 | Hardware decode re-read | CI none | in release: 99 % | close | n |
| 388 | The reports' plan and runs | REPORT-VERDICT-2 done; CI none | study, page belongs in `docs/` (above): 79 %, the second run missing | gather its sections | n |
| 389 | 8-bit depth cut for hardware decode | CI none | study, page belongs in `docs/` (above): 76 %, §10 missing | gather §10 | n |
| 390 | Optimal-quality series behind `--optimal-quality` | OQ-INGEST-REVIEW; CI green | in release: 97 % | close | n |
| 391 | Transport design inventory | CI none | in release, rewritten: 89 %; `docs/transport/design.md` and `stacks.md` rewritten 12-09 to 12-24 | close | n |
| 392 | Every route for a checked 10-bit hardware frame | CI none | in release: 100 % | close | n |
| 393 | D0's hardware-decode probe | HW-PROBE-PAGE-REVIEW; CI none | in release: 99 % | close | n |
| 394 | Cache arms' rig | reviewed; CI none | study, kept on its branch (above) | owner | n |
| 395 | Reports' rig | reviewed; CI none | study, kept on its branch (above) | owner | n |
| 396 | docs/native: paused 11-15, how to resume | CI none | in release: 97 % | close | n |
| 397 | Mobile decode options | reviewed; CI none | study, page belongs in `docs/` (above): 3 % | gather the pages | n |
| 398 | Codecs line's frozen list into a staging branch | CI none | replaced by #379 (unified-codecs, in the release); 31 %: lab rows and `lab/htj2k-progressive/layers` kept in history only (`docs/av1/README.md` §Paths kept in history only, M1) | close | n |
| 399 | Server line's frozen list into a staging branch | CI none | replaced by #380 and the later `docs/WIRE.md`; 16 %: `lab/ask-ahead` rows, its study pages in the release (`ask-during-a-fill.md`, `what-a-scroll-ahead-asks.md`) | close | n |

No row appended: nothing forgotten has a reader gain. The three studies are named for the owner; gathering their pages is a
docs change, not a forgotten product change.
