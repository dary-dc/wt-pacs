# Open PRs after gather 13: which one word closes

OPEN-PRS-AFTER-GATHER-13, 2026-12-27. The 400 PRs open at 00:35 UTC, read by the GitHub REST API (`open.json`); rewritten in place by
OPEN-PRS-AFTER-GATHER-13-FIX at 02:15 UTC (406 open: six new, eight moved), §Since the fix.

**Method.** `cmp.py` (here) gives each PR's head against gather 13 (`claude/release-gather-13` `f85ee6319`, PR 999) and
`claude/release-v0` `2c2fc1849`: ancestry first; when neither holds it, the share of the PR's own added lines (merge-base
with its base, to its head) found in gather 13's same file (`cmp.json`: `found`/`added`). The 272 PRs judged by
OPEN-PRS-NOTHING-LOST-1 to -3 (12-25) keep their verdicts (`old.json`) unless the ancestry changed or the step they named
has happened; the 154 opened or updated since 12-25 07:00 UTC (and 844, 857, 870) are judged here from their status files
(`verdicts.py`). `table.py` writes the lists and the rows.
*Limits:* the share is a text match (a moved or reworded line counts as missing); `docs/queue/` and `docs/lines/` are left
out; "reviewed" is a status file's Result, not this row's re-read; a carried verdict is not re-checked past its ancestry.

Counts: 192 carried, 57 app, 54 in the release, 45 inside gather 13, 33 waiting, 19 study, kept on its branch, 2 replaced, 2 forgotten, 1 study the release cites not, 1 lab only, kept.

**Inside gather 13 needs care at the close.** A PR into `claude/release-v0` whose head becomes an ancestor of it is marked
merged by GitHub when 999 is merged (the 999 chain: 972, 975, 994, 999); 950 and 955 are into
`claude/controllers-by-spec` and close by hand. This holds only if 999 is merged by a merge commit: a squash or a rebase
makes no listed head an ancestor, and all 45 then close by hand.

## Close now (157)

In the release (head an ancestor of `release-v0`, or by content per the earlier tables), replaced, not adopted, or a note.
A close on a condition ("close when/once/with X") is here only when X has happened: each PR it names merged (854, 861)
or itself in this list (632 with 654 and 664; 695 with 694); a condition naming no PR is here only when it is the owner's
word (400, 495 to 501). The rest are in *Keep* with the condition as their step (739, 744, 775: #785 is open).

37, 39, 40, 96, 205, 214, 215, 217, 257, 265, 303, 309, 327, 328, 330, 336, 337, 343, 344, 345, 346, 347, 348, 349, 351, 352, 353, 354, 355, 356, 359, 360, 361, 362, 363, 364, 365, 367, 369, 370, 372, 373, 374, 375, 376, 377, 378, 379, 380, 381, 382, 384, 385, 386, 387, 390, 391, 392, 393, 396, 398, 399, 400, 401, 403, 406, 411, 412, 414, 424, 438, 473, 481, 482, 483, 484, 495, 496, 498, 499, 500, 501, 502, 507, 576, 577, 579, 581, 586, 590, 602, 605, 606, 609, 614, 615, 617, 618, 624, 626, 627, 628, 630, 632, 633, 654, 657, 662, 664, 667, 683, 694, 695, 697, 699, 707, 710, 715, 716, 717, 721, 723, 725, 726, 731, 733, 736, 747, 750, 751, 752, 760, 761, 771, 780, 793, 799, 818, 819, 823, 831, 832, 833, 835, 838, 842, 846, 848, 852, 853, 864, 865, 866, 867, 868, 870, 949

## Close once 999 is merged (45)

Head an ancestor of `f85ee6319` (999 merged by a merge commit; see above):

844, 883, 890, 898, 902, 903, 905, 911, 913, 914, 915, 916, 917, 918, 919, 921, 922, 924, 927, 930, 932, 935, 939, 941, 946, 950, 955, 958, 960, 962, 963, 964, 965, 969, 972, 973, 975, 979, 985, 986, 987, 988, 991, 992, 994

## Keep (147), with the next step and its owner

"the coordinator's gather row" names no row yet: none in the queue names these PRs (checked 02:15 UTC).

* 998, 1020, 1025, 1026, 1029, 1030, 1032, 1034, 1035, 1036, 1037: close once 1044 is merged (by hand: 998 alone is into release-v0)
* 880, 882, 897, 900, 925, 967, 982: a gather row for reviewed studies the release does not cite (the coordinator; none names it yet)
* 891, 937, 951, 993, 1027, 1031, 1038: with the list: DEPLOY-WITH-LIST
* 255, 368, 394, 395: owner
* 193, 297, 300: with #255
* 739, 744, 775: close when #785 is decided
* 968, 976, 978: the native stack's route (owner, D10)
* 408, 526: the owner: archive on its branch, close
* 489, 490: sitting D
* 678, 705: with 648
* 735, 776: keep with the app line
* 763, 812: owner answers D6
* 768, 778: judge with #753
* 829, 860: judge with #788 at the phone sitting
* 840, 850: keep with #826
* 841, 855: owner says whether a threaded decoder is wanted
* 879, 884: the owner: ARM-DECODE-SIMD-FIX-REVIEW's question (Arm fast paths in the app routes' price); then the coordinator's gather row or archive on its branch, close
* 886, 936: a gather row (the coordinator; RELEASE-GATHER-14 did not name it, none names it yet)
* 907, 934: the owner: NATIVE-CHANGE-ON-APPLE-SEND-ERROR-REVIEW's question (a cell that cuts mid-frame); then the coordinator's gather row
* 942, 980: with 648 (its runs)
* 1044, 1047: the owner's merge, after 999
* 332: the run
* 388: gather its sections (the coordinator)
* 389: gather §10 (the coordinator)
* 397: STUDY-PAGES-GATHER left out docs/decode/mobile/ (the phone decode pages) (the owner: a row to bring its rows or correct it); gather the pages
* 404: owner: close or merge
* 405: the owner: archive on its branch (codecs.md cites it there), close
* 409: the owner: archive on its branch (its rows are on claude/phone-run-2), close
* 420: STUDY-PAGES-GATHER left out docs/av1/vl-criterion.md (the owner: a row to bring its rows or correct it); bring the page into `docs/av1/` with the next docs gather
* 436: the owner: archive on its branch (merged into claude/phone-run-2), close
* 480: the phone list's owner
* 497: STUDY-PAGES-GATHER left out docs/client/evidence/one-mode.md (the owner: a row to bring its rows or correct it); bring the page in with the next docs gather; owner's into `main`
* 503: bring the section with the next docs gather; owner's into `main`
* 505: bring it into `docs/transport/evidence/` (re-check its Safari rows first: D2) (the coordinator, after the owner's D2)
* 506: after the release
* 508: with 506
* 513: put it on the next decision page, or close (the coordinator)
* 519: STUDY-PAGES-GATHER left out docs/transport/link-ceiling.md (the owner: a row to bring its rows or correct it); bring the page into `docs/transport/evidence/`
* 522: next decision page (the coordinator)
* 524: 1047 carries docs/design/exact-behind-fill.md; bring the page in beside `one-downloader.md`
* 570: owner reads ADR §9
* 603: owner: lab-get server path in or out
* 646: STUDY-PAGES-GATHER left out docs/client/evidence/idle-decoders.md (the owner: a row to bring its rows or correct it); owner: run the phone session, choose the defaults
* 648: schedule the disk runs (the coordinator)
* 658: STUDY-PAGES-GATHER left out docs/transport/evidence/a-jump-during-a-fill.md, the-window-from-the-delivered-rate.md (the owner: a row to bring its rows or correct it); rebase off the jump stop after T1 decides
* 669: owner: take it, or order the second run
* 700: owner: HTTP/3 for the page, yes or no
* 701: phone cell first (FETCH-FILL-PHONE-TOOLS)
* 702: none until on demand is a goal (the owner)
* 703: with #785 after T1
* 704: with 700
* 718: owner: keep the policer-cause stack or close
* 719: with 718
* 722: owner: merge, reinstall the profile
* 724: owner: decide T1, then gather it
* 729: carry §5 and the design line into release docs
* 730: run at the owner's phone sitting
* 732: keep until the controller choice (T1) (the owner)
* 742: decide with #796
* 745: merge when the sitting's rows arrive
* 753: STUDY-PAGES-GATHER left out docs/native/evidence/first-version.md (the owner: a row to bring its rows or correct it); unsure: whether release docs or the app line take it
* 754: keep the page on its branch or close (the owner)
* 755: merge #777 into it, then into release docs
* 757: merge if SIMPLIFY-NOW gets its yes
* 758: merge f5435574f after the owner's yes
* 762: STUDY-PAGES-GATHER left out docs/native/evidence/switch-cases.md, switches-how-often.md (the owner: a row to bring its rows or correct it); merge with the native stack
* 764: run its review; rerun when iOS 27 exists (the coordinator)
* 767: port the rig-limits.md paragraph to release (the coordinator)
* 777: STUDY-PAGES-GATHER left out docs/server/evidence/load-by-transport.md (777 holds 755) (the owner: a row to bring its rows or correct it); merge into #755, then into release docs
* 785: STUDY-PAGES-GATHER left out docs/transport/evidence/bbr-clock-at-start.md (the owner: a row to bring its rows or correct it); decide T1
* 788: name the native stack's route to release
* 794: 1047 carries docs/proposals/next-simplifications.md; owner answers D10
* 796: owner picks form A or B
* 806: owner answers D10
* 809: move the page onto release docs (the coordinator)
* 826: STUDY-PAGES-GATHER left out docs/design/protocol-metrics.md (the owner: a row to bring its rows or correct it); keep with #763 as the messages' study
* 834: keep on its branch with the #788 stack
* 836: land with #837 in the app stack
* 837: after that review, with the app stack
* 845: keep with the #788 stack
* 851: owner's yes to the removals
* 856: carry its verdict into the release's protocol docs (the coordinator)
* 857: the owner: 0-RTT in or out (ZERO-RTT-GATED's Result); out: archive on its branch, close
* 859: keep with #850
* 863: judge with #730 at the phone sitting
* 876: 1047 carries docs/what-the-tests-reach.md; its tests: a gather row (the coordinator; none names them yet)
* 945: STUDY-PAGES-GATHER left out docs/native/evidence/reconnect-after-a-loss.md (the owner: a row to bring its rows or correct it); the native stack's route (owner, D10)
* 959: RELEASE-NEXT-WHOLE, then the owner
* 999: the owner's merge, after 972, 975, 994
* 1015: its fix review; with 796 (D2)
* 1019: a gather row (the coordinator; none names it yet)
* 1021: DEPLOY-READY, then the owner
* 1023: SAFARI-PAINT-DOCUMENTED-WAYS-FIX-2 (running) and its review
* 1028: a review row; with 1021
* 1033: none; close when DEPLOY-READY has read it
* 1039: LIST-IN-THE-PRODUCT-BRANCH-FIX-REVIEW, DEPLOY-WITH-LIST
* 1041: LIST-UNDER-CUBIC-ON-FIXED-TIP and its review
* 1042: NATIVE-REDIAL-ASKS-OWED-FIX-REVIEW
* 1043: with 1048, then a gather row (the coordinator; none names it yet)
* 1045: CUBIC-QUEUE-CAP-BUILD (running), then its run
* 1046: TEST-GAPS-2-REVIEW
* 1048: OVERTAKEN-DIAL-NO-EFFECTS-REVIEW

## The app's PRs (57), for the app routes session, not judged

871, 875, 878, 881, 885, 888, 889, 896, 901, 906, 909, 920, 923, 928, 929, 931, 938, 943, 947, 948, 952, 953, 956, 957, 961, 966, 970, 971, 974, 977, 981, 983, 984, 989, 995, 996, 1000, 1001, 1002, 1003, 1004, 1005, 1006, 1007, 1008, 1009, 1010, 1011, 1012, 1013, 1014, 1016, 1017, 1018, 1022, 1024, 1040

## Since the fix (02:15 UTC)

* New since 00:35: 1043, 1045, 1048 (into `claude/release-gather-13`), 1044, 1046, 1047 (into `claude/release-v0`).
  Moved: 1016, 1017, 1018, 1040 (app, not judged), 1019, 1023, 1029, 1041. Each has its row in §Every PR; none is an
  ancestor of `f85ee6319` or `release-v0` (`cmp.py` on these fourteen, spliced into `cmp.json`).
* RELEASE-GATHER-14 is done and reviewed: 1044 holds 998, 1020, 1025, 1026, 1029, 1030, 1032, 1034, 1035, 1036 and 1037
  (each head an ancestor of `c955fdc5c`). Their step "RELEASE-GATHER-14 (queued)" has happened; it is now "close once
  1044 is merged". Only 998 is into `claude/release-v0`; the others are into `claude/release-gather-13` and close by hand.
* STUDY-PAGES-GATHER is done (1047): it carried 524, 794 and 876's pages and left the other twelve out (own links absent
  from the tree; 753 contradicts the release's re-dial section). Their step says so (§Every PR); the owner's decision is
  its Result's: rows to bring each page's rows along or correct it.

## Study pages the release cites, reviewed, only on a branch

Appended: STUDY-PAGES-GATHER and its review (`docs/queue-measure-2026-12-22.md`): each page below taken by path from the
PR's head (its last review passed), the phone decode pages first; nothing else of the PR. Citation checked by name in
`f85ee6319`'s tree outside `docs/queue/`.

| PR | head | page | cited by (in gather 13) |
| --- | --- | --- | --- |
| 397 | 0dcb3baf9 | `docs/decode/mobile/` (the phone decode options) | `docs/client/design.md`, `non-cine-series.md`, `device-model.md` |
| 420 | 4accfdb3c | `docs/av1/vl-criterion.md` | `docs/client/evidence/exact-unasked.md` |
| 497 | 6de386331 | `docs/client/evidence/one-mode.md` | `ask-model.md`, `docs/design/api-v0.md`, `docs/paths-inventory.md` |
| 519 | 708615b98 | `docs/transport/link-ceiling.md` | `one-downloader.md` (by branch) |
| 524 | 050087d5b | `docs/design/exact-behind-fill.md` | `exact-frame-behind-the-fill.md`, `one-downloader.md` |
| 646 | ff0a8361f | `docs/client/evidence/idle-decoders.md` | `one-connection-for-both-series.md`, `one-downloader.md` |
| 658 | 56e6a4ddd | `a-jump-during-a-fill.md`, `the-window-from-the-delivered-rate.md` | `keep-ahead-depth.md`, `transport-by-link.md`, `tcp-controllers.md` |
| 753 | 377388818 | `docs/native/evidence/first-version.md` | `network-callback-times.md` |
| 777 | a5e352555 | `docs/server/evidence/load-by-transport.md` (holds 755) | `docs/WIRE.md`, `deploy/README.md`, `cpu-quota.md` |
| 762 | 6bf157237 | `switch-cases.md`, `switches-how-often.md` | `breaks-by-cause.md`, `reconnect-only-cases.md` |
| 785 | 6cf1d9535 | `docs/transport/evidence/bbr-clock-at-start.md` | `transport-conclusions.md` |
| 794 | 90f00f177 | `docs/proposals/next-simplifications.md` | `docs/paths-inventory.md` |
| 826 | d9b23a625 | `docs/design/protocol-metrics.md` | `docs/lab-only-in-the-product.md` |
| 876 | 8fc21da34 | `docs/what-the-tests-reach.md` | `what-the-page-shows-on-failure.md` |
| 945 | 099f0482b | `docs/native/evidence/reconnect-after-a-loss.md` | `a-frame-lost-in-an-outage.md` |

Left out, named: 388 and 389 (no review on record), 754 and 764 (no review row), 1019 (under fix: CUBIC-ON-A-DEEP-QUEUE-FIX), 489 (`round-2.md`,
cited by `docs/client/design.md`; its phone rows wait on sitting D).

## Every PR

`share`: R ancestor of the release, G of gather 13, else lines found/added in gather 13. Verdict `carried:` is the 12-25 table's.

| PR | base | share | title | verdict | next |
| --- | --- | --- | --- | --- | --- |
| 37 | av1-unified-mainbase | 44127/58782 | Proposal (experimental, do not merge): 38 400-byte initial window as t | carried: not adopted: "do not merge"; plan.md "close; archive" (U12, O12); 85 %, the rest old lab rows and rigs | owner: close |
| 39 | av1-unified-mainbase | 2/17 | Proposal (trade-off, do not merge): asks first under a 6 MiB send wind | carried: not adopted: "do not merge"; plan.md close (U12); 0 of 15 lines | close |
| 40 | av1-unified-mainbase | 2/13 | Proposal (trade-off, do not merge): cubic-classify as the default cong | carried: not adopted: as #39; 1 of 12 | close |
| 96 | av1-unified-mainbase | 75/300 | Row 276 ONEQUEUEPRODUCT: the one queue with the send window as product | carried: replaced: plan.md close (U12); the planner and dispatch rewritten since (27 %) | close |
| 193 | av1-unified-mainbase | 0/271 | docs/viewer: the viewer product's requirements, on their sources | carried: waits (above) | with #255 |
| 205 | av1-unified-mainbase | 0/0 | Day summary 2026-10-27 — not to merge | carried: a note "not to merge" (plan.md U15) | close |
| 214 | viewer-architecture | 2/2535 | Spike (throwaway, not for the product): the viewer architecture's pre- | carried: study, kept on its branch: plan.md "close; archive" (U15) | close |
| 215 | viewer-requirement-fixes | 513/576 | viewer A, step 1: a 1:1 mode, so the painter's exactness reaches the s | carried: not adopted: viewer.md "conflicts with the tip"; plan.md close (U18); 89 % (docs), the check page absent | close |
| 217 | av1-unified-mainbase | 0/67 | Merge order 2026-10-28 — not to merge | carried: a note "not to merge" | close |
| 255 | main | 1003/1403 | Viewer (paused by the owner 2026-10-30) | carried: waits (above) | owner |
| 257 | main | 0/79 | Blockers 2026-10-29 — not to merge | carried: a note "not to merge" | close |
| 265 | core | 2051/3548 | Core: Experiment 2 run (waitAhead) | carried: study, kept on its branch: its rows (`lab/viewer/rows-wait-ahead*.jsonl`) not in the release; plan.md "close; archive after M3" (U4); 58 % | close |
| 297 | line-viewer | 2/2135 | viewer: a seam for our painter inside Cornerstone3D | carried: waits (above) | with #255 |
| 300 | line-viewer | 5/5358 | viewer: the seam on our real core, option B's costs, what is verified, | carried: waits (above) | with #255 |
| 303 | core | 70/201 | av1: onePass (single-pass merge, mono_chrome chroma skip) ported to co | carried: not adopted: plan.md "lacks mainbase's signed 8-bit range fix" (U21, M3); the release has the fix, not onePass | close |
| 309 | av1-unified-mainbase | 5412/5910 | Paint depth: a reduced-depth preview painted at its own depth, behind  | carried: not adopted: plan.md archive (U11), kept out of unified-codecs (M6); 95 % of lines are its rows, its lab page absent | close |
| 327 | oq-client | 15/32 | viewer: optimal quality review fixes — pairing checks the source, a fa | carried: in release, rewritten: plan.md "close as carried" (D5); the source check is `sourceFingerprint` (#364, `client/viewer/dial-link.js:12`); 41 % | close |
| 328 | core | 756/1183 | OQ-DEPTHCUT: the depth cut — a D > 10 series' optimal quality at 10 bi | carried: in release, rewritten: plan.md "close as carried" (D5); 60 % | close |
| 330 | core | 110/117 | README: the viewer on an Android phone over USB | carried: in release: 92 % | close |
| 332 | av1-noise-point | 557/558 | docs/av1: the noise ratio as a visually-lossless criterion, theory and | carried: waits (above) | the run |
| 336 | core | 1/1 | deploy: the image's workspace stage copies client/native | carried: in release: 1 of 1 | close |
| 337 | core | 19/49 | av1: a signed 8-bit payload off centre decodes as 9 bits (port of faf6 | carried: in release: the rule as #345 corrected it, `av1-frame.js:31-32` | close |
| 343 | phone-setup | 13/33 | README: the phone section serves a pair (exact series on 4434) | carried: in release: 96 % | close |
| 344 | phone-setup | 6/6 | README (phone): the Build number path per maker; no phone.env without  | carried: in release: 100 % | close |
| 345 | core-int8 | 26/31 | av1: a signed payload under 8 bits past offset 128 decodes as two byte | carried: in release: `fitsInt8`, `decode.rs:117` | close |
| 346 | oq-depth-cut | 194/280 | DEMO-E2E: the optimal-quality demo end to end in headless Chromium; RE | carried: in release, rewritten: 66 %, demo-check and README since rewritten | close |
| 347 | docs-lines-oq-webcodecs | 0/0 | docs/lines/optimal-quality: the demo run end to end (DEMO-E2E) | carried: line doc only, nothing to compare | close |
| 348 | oq-depth-cut | 37/50 | oq-depth-cut review: four tests the surviving mutants asked for; the c | carried: in release, rewritten: 71 % | close |
| 349 | core | 22/29 | downloader: a frame the page asks during a fill is decoded once (the d | carried: in release: `downloader.js:315-316` | close |
| 351 | core | 4925/10334 | core-next: the demo's path into core, merge by merge | carried: in release, rewritten: 69 %; release.md "every branch in the release"; `lab/av1/decode/breakdown` absent (cited only in `docs/av1/audit-decode.md`, `top-first.md`) | close |
| 352 | av1-groups | 16/16 | Groups: settings amendment, pre-registered (theory and protocol only) | carried: in release: 100 % | close |
| 353 | core-next | 27/35 | core-next fixes: signed 8-bit painted, the web image's missing module, | carried: in release, rewritten: 74 % | close |
| 354 | core-next-fixes | 62/98 | Demo end to end from a fresh clone: the certificate renewed first, REA | carried: in release, rewritten: 74 % | close |
| 355 | core | 5039/10490 | demo-fixes-0: the demo build finished on the demo tip (gate-cloud, dou | carried: in release, rewritten: 69 % (as #351) | close |
| 356 | demo-fixes-0 | 63/91 | client/README: optimal quality, for a presenter (proposed) | carried: in release, rewritten: 67 %; codecs.md "stale drafts whose branches the release carries" | close |
| 359 | demo-fixes-0 | 884/889 | docs/devices §7: the demo's phone run, pre-registered | carried: in release: 100 % (821 of 824 lines) | close |
| 360 | demo-fixes-0 | 106/142 | The phone demo from a laptop without installs | carried: in release: 84 % | close |
| 361 | demo-fixes-0 | 1/7 | demo-check: --view page/worker; the view worker on all 20 demo series | carried: in release: 88 % | close |
| 362 | demo-fixes-0 | 68/74 | demo-check.mjs: Lossless checked against the paint that wrote it, Home | carried: in release: 91 % | close |
| 363 | core | 5467/10975 | Demo fixes, round 1: the red team's tests pass, the blind review's fin | carried: in release, rewritten: 70 % (as #351) | close |
| 364 | demo-fixes-1 | 85/108 | The pairing's source check: sourceFingerprint written by every ingest, | carried: in release: 79 %, `dial-link.js:12` | close |
| 365 | demo-fixes-1 | 603/721 | DEMO-UX: the demo's label, status line, slice slider and show list, wi | carried: in release, rewritten: 85 % | close |
| 367 | core | 6451/9012 | Demo fixes, round 2: the web image serves a pair; the demo's UX, the s | carried: replaced by #509 (the release into `main`, merged 12-17); 86 % | close |
| 368 | demo-fixes-2 | 63/1818 | Proposal, not for the demo: an optimal-quality frame's integrity and c | carried: waits (above) | owner |
| 369 | demo-fixes-2 | 469/625 | PHONE-TOOLS: tooling for the phone run (image revision, telemetry imag | carried: not adopted: client.md "a proposal kept out of the unified branch"; 79 % | close |
| 370 | demo-fixes-2 | 607/1150 | Client telemetry in the product: the load report, sampled, off by defa | carried: replaced: client.md "superseded by the visit's" report; 59 % | close |
| 372 | demo-fixes-2 | 2/237 | DEMO-NETWORK: the room's network check on arrival | carried: not adopted: MERGE-INVENTORY-2 M6 "not-merged"; 3 % | close |
| 373 | av1-corrections | 460/464 | Audit protocols B0, B, A and C measured | carried: in release: 93 % | close |
| 374 | demo-fixes-2 | 210/325 | NAMES-1: NAMES-FIND's renames on the demo tip (for after the merge) | carried: in release, rewritten: 72 % (renames not checked one by one) | close |
| 375 | demo-fixes-2 | 127/177 | CLEAN-2: what CLEAN-PRODUCT left (one pair starter, the product's one  | carried: in release: 82 %; proposals.md "carried by claude/unified" | close |
| 376 | demo-fixes-2 | 133/138 | client/transport: a decode deadline that fires late on a stopped page  | carried: in release: 96 % | close |
| 377 | phone-tools | 7/7 | lab/phone/beacon: record the page's visibility, freezes and resumes (H | carried: in release: 100 % | close |
| 378 | demo-fixes-2 | 107/626 | client/view: a lost exact ask is asked again while the reader stays (t | carried: in release, rewritten (14 % of lines; the behaviour and its tests there, `client/README.md:388-390`) | close |
| 379 | av1-unified-mainbase | 16/17 | UNIFY-CODECS: the codecs line's unified proposal branch (#350, #340) | carried: in release: 94 % | close |
| 380 | line-server | 2/2 | Unified server line: claude/line-server as it stands, the two lab arms | carried: in release: 100 % | close |
| 381 | line-pacs | 70/77 | unified-pacs: line-pacs with the six commits its 10-30 assembly missed | carried: in release: 90 % | close |
| 382 | core | 6752/9242 | UNIFY-CLIENT: the client line's unified branch (demo tip + CLEAN-2 + N | carried: in release, rewritten: 87 % | close |
| 384 | unified-client | 5010/5210 | docs/client: one home for the client's design, evidence and work state | carried: in release: 98 % | close |
| 385 | docs-client | 802/809 | The cache's plan: a sourced screen, a best effort per survivor, then a | carried: in release: 99 % | close |
| 386 | docs-client | 1/2 | The reader's link profiles, and where each delivery arm binds on them | carried: in release: 99 % | close |
| 387 | docs-client | 381/385 | Hardware decode re-read for the optimal-quality view (HW-DECODE-DEEP) | carried: in release: 99 % | close |
| 388 | docs-client | 1179/1494 | report-plan: the client's reports, surveyed, screened and designed per | carried: study, page belongs in `docs/` (above): 79 %, the second run missing | gather its sections (the coordinator) |
| 389 | docs-client | 378/1530 | An 8-bit depth cut for hardware decode: theory and a pre-registered pr | carried: study, page belongs in `docs/` (above): 76 %, §10 missing | gather §10 (the coordinator) |
| 390 | unified-client | 95/106 | ingest/from-parser: the optimal-quality series behind --optimal-qualit | carried: in release: 97 % | close |
| 391 | docs-client | 540/607 | transport: design.md, an inventory of what is decided and what is open | carried: in release, rewritten: 89 %; `docs/transport/design.md` and `stacks.md` rewritten 12-09 to 12-24 | close |
| 392 | docs-client | 278/278 | docs/decode: every route for a checked 10-bit hardware AV1 frame, rank | carried: in release: 100 % | close |
| 393 | docs-client | 131/135 | lab/devices: D0's hardware-decode probe | carried: in release: 99 % | close |
| 394 | docs-client | 6/7838 | lab/cache-arms: the cache arms' rig (ring, seam, rules above it, floor | carried: study, kept on its branch (above) | owner |
| 395 | docs-client | 34/71661 | lab/report-arms: the reports' rig (REPORT-BUILD-HARNESS), off and stub | carried: study, kept on its branch (above) | owner |
| 396 | docs-client | 42/43 | docs/native: paused 2026-11-15; a status screen and how to resume | carried: in release: 97 % | close |
| 397 | docs-client | 0/6588 | docs/decode/mobile: decode options on a phone's browser | carried: study, page belongs in `docs/` (above): 3 % | STUDY-PAGES-GATHER left out docs/decode/mobile/ (the phone decode pages) (the owner: a row to bring its rows or correct it); gather the pages |
| 398 | unified-codecs | 21441/64853 | MERGE-A-CODECS: the codecs line's frozen list merged into a staging br | carried: replaced by #379 (unified-codecs, in the release); 31 %: lab rows and `lab/htj2k-progressive/layers` kept in history only (`docs/av1/README.md` §Paths kept in history only, M1) | close |
| 399 | unified-server | 465/3602 | MERGE-A-SERVER: the server line's frozen list merged into a staging br | carried: replaced by #380 and the later `docs/WIRE.md`; 16 %: `lab/ask-ahead` rows, its study pages in the release (`ask-during-a-fill.md`, `what-a-scroll-ahead-asks.md`) | close |
| 400 | hw-probe | 31/1729 | lab/devices: the phone round's one-press runner (RUNNER-AUTO), tested  | carried: kept on its branch: an ancestor of `claude/phone-run-2`; not in the release (`client.md` §PRs: "the owner's 11-14 to 16 decisions; none in the release") | none; close with the owner's inventory call |
| 401 | unified-client | 13100/72957 | Stage A, client line: 62 merges into claude/merge-a-client (MERGE-A-CL | carried: overtaken: the unification by merges (PR 402 into `main`) | close |
| 403 | docs-client | 65/10441 | lab/transport-arms: the transport comparison's build — a GET path (HTT | carried: study kept on its branch; `transport.md` §PRs: "PRs 391, 403, 473: merge or close"; decision page not written | owner: close; the results are in `docs/transport/evidence/stacks.md` |
| 404 | unified | 70151/210569 | do not merge: review — docs/agents/: the rules every agent follows, on | carried: waits: "the owner's inventory call" (coordination §PRs 12-16); `CLAUDE.md` §Agents kept the rules instead | owner: close or merge |
| 405 | unified | 70151/217835 | do not merge: decision pages | carried: study kept on its branch; `codecs.md` cites `claude/reviews-2026-11-28:docs/decisions/exact-frame-layout.md` | the owner: archive on its branch (codecs.md cites it there), close |
| 406 | unified | 71079/225270 | lab/delivery: the delivery comparison's protocol and its cloud rig | carried: kept on its branch: "outside the release ... the owner's" (`release.md` §PRs) | owner: close |
| 408 | unified | 71217/211851 | htj2k-tiles stage 3: A1's arm D+T1 and its mutant | carried: study kept on its branch (`codecs.md` §PRs) | the owner: archive on its branch, close |
| 409 | unified | 71082/249603 | do not merge: phone run 2026-11-21 | carried: kept on its branch, carried by `claude/phone-run-2` | the owner: archive on its branch (its rows are on claude/phone-run-2), close |
| 411 | unified | 70681/210474 | Remove the frame clock's arms, page, driver and README (git revert 24b | carried: in release by content (code 10/10; merged by RELEASE-REMOVALS at `6dea48491`) | close (the owner's) |
| 412 | unified | R | Remove handoff/: the metadata hand-off of PR 113, folded into docs/ing | in the release: head an ancestor of release-v0 (was: in release: ancestor) | close |
| 414 | docs-client | 1/1 | docs/decode/mobile: a device model, and the 2026-11-21 phone round's p | carried: in release: `device-model.md` the same blob (DOCS-SYNC-1120) | close |
| 420 | unified | 0/11610 | docs/av1: what the optimal-quality view may claim with no reader study | carried: study, page not in the release: `docs/av1/vl-criterion.md` absent, cited by branch from `exact-unasked.md` | STUDY-PAGES-GATHER left out docs/av1/vl-criterion.md (the owner: a row to bring its rows or correct it); bring the page into `docs/av1/` with the next docs gather |
| 424 | unified | R | lab/Cargo.toml: the five lab crates no product feature names in a work | in the release: head an ancestor of release-v0 (was: in release: ancestor) | close |
| 436 | phone-run | 0/142 | BEACON-LOSS: the round's last batch under Chrome's 64 KiB keepalive qu | carried: kept on its branch: merged into `claude/phone-run-2` by PHONE-ROUND-2-PREP | the owner: archive on its branch (merged into claude/phone-run-2), close |
| 438 | unified | R | client/view: a refused frame is withheld, the view cleared in its plac | in the release: head an ancestor of release-v0 (was: in release: ancestor (RELEASE-FIX-438)) | close |
| 473 | eval-release | R | Asks first, the one media shape: every frame on its own stream, asks r | in the release: head an ancestor of release-v0 (was: in release: ancestor; "held by its rule" (T3)) | close |
| 480 | main | 10/167 | lab/devices: cell M17, lossy HTJ2K against lossless on the phone | carried: forgotten (above) | the phone list's owner |
| 481 | eval-release | R | The window live: ?strip=1, a cell a frame (WINDOW-STRIP; not to merge  | in the release: head an ancestor of release-v0 (was: in release: ancestor) | close |
| 482 | main | 0/8 | docs/reviews/pr-450.md: PR 450 read at c5b811b9b for the merge into ma | carried: overtaken: PR 450 merged into `main` | close |
| 483 | eval-release | R | The visit report: sent by the user's choice, kept by nginx, downloadab | in the release: head an ancestor of release-v0 (was: in release: ancestor (later reshaped; reports now in D4)) | close |
| 484 | eval-release | R | LOSSLESS-STAYS: a slice asked lossless stays lossless | in the release: head an ancestor of release-v0 (was: in release: ancestor) | close |
| 489 | phone-run-2 | 2/503 | lab/devices: cell 1 from static HTTPS, for the middle-band phone | carried: waits: sitting D (above) | sitting D |
| 490 | main | 152/4701 | Hardware decode on one screen; the phone's probe; corrections in place | carried: waits: sitting D; the owner's word (above) | sitting D |
| 495 | release-2026-12-04 | 48/63 | A frame checked false is withheld, never painted | carried: in release by content (code 5 of 6 files the same; coordination §PRs "in the release") | close with the owner's yes |
| 496 | release-2026-12-04 | 48/59 | Native path off by default: wt-pacs/1 behind --raw-quic, client/native | carried: in release by content (code 4/4) | close with the owner's yes |
| 497 | main | 0/2269 | docs/design/modes.md: one mode, stated and pre-registered (MODES-ONE) | carried: study, page not in the release: `docs/design/modes.md` absent, cited from `keep-ahead-depth.md` and `codecs.md` | STUDY-PAGES-GATHER left out docs/client/evidence/one-mode.md (the owner: a row to bring its rows or correct it); bring the page in with the next docs gather; owner's into `main` |
| 498 | release-2026-12-07 | 29/38 | deploy: no plain-HTTP page beside 443, and HSTS on 443 | carried: in release by content (coordination §PRs) | close with the owner's yes |
| 499 | release-2026-12-07 | 228/256 | Both wires admit a page's Origin only from the dialled host or a list | carried: in release by content (code 9 of 10 files) | close with the owner's yes |
| 500 | release-2026-12-07 | 188/210 | deploy: certificate renewal by a hook, one restart and a reload; the t | carried: in release by content (code 9 of 11 files) | close with the owner's yes |
| 501 | release-2026-12-07 | 408/445 | The admission bound: sessions in all and per address, refused before t | carried: in release by content (code 10 of 11 files) | close with the owner's yes |
| 502 | release-2026-12-07 | 3/218 | Code under a build key: a page reopened after a deploy runs that deplo | carried: not adopted: "dropped by the owner 12-15" (coordination §PRs; `client.md` "out of V0") | close (the owner's) |
| 503 | main | 0/512 | M-R2 measured: rsync's -z leaves the file list uncompressed | carried: study, page not in the release: `docs/ingest/rsync-updates.md` lacks its section; rows on the branch | bring the section with the next docs gather; owner's into `main` |
| 505 | eval-release | 0/61 | WebTransport status, layer by layer: sources verified; §3 corrected to | carried: study, page not in the release: `docs/transport/evidence/webtransport-status.md` absent, no citation | bring it into `docs/transport/evidence/` (re-check its Safari rows first: D2) (the coordinator, after the owner's D2) |
| 506 | eval-release | 10/1145 | Paint: a picture edge on a pixel centre, decided by the scissor | carried: waits: known limit (the owner, 12-15) (above) | after the release |
| 507 | main | R | Connection migration: what the vendors and standards say | in the release: head an ancestor of release-v0 (was: in release: ancestor) | close |
| 508 | paint-edge-row | 2/627 | Paint: the quad on whole pixels in place of the scissor | carried: waits: as 506 | with 506 |
| 513 | release-v0 | 1275/1542 | docs/design/api-v0: four candidates from the owner's reading (E-H) | carried: waits: B2 "is the owner's: accept with a line or one more fix round" (API-V0-GATHER, 12-10); left out of the release | put it on the next decision page, or close (the coordinator) |
| 519 | release-v0 | 0/935 | LINK-CEILING: the floor of each timed metric per link, beside the meas | carried: study, page not in the release: `docs/transport/link-ceiling.md` absent, cited by branch (`708615b98`) from `one-downloader.md` | STUDY-PAGES-GATHER left out docs/transport/link-ceiling.md (the owner: a row to bring its rows or correct it); bring the page into `docs/transport/evidence/` |
| 522 | release-v0 | 0/95 | TCP-IDLE-ADOPT: the TCP restart after idle in the deploy, measured; no | carried: waits: the owner's call (above) | next decision page (the coordinator) |
| 524 | main | 0/207 | docs/design/exact-behind-fill.md: why a press during the fill waits, a | carried: study, page not in the release: `docs/design/exact-behind-fill.md` absent, cited by name from `one-downloader.md` (a link the release cannot resolve) | 1047 carries docs/design/exact-behind-fill.md; bring the page in beside `one-downloader.md` |
| 526 | release-v0 | 0/806 | US-ELEMENT-BENCH: the element candidates against the worker decoders,  | carried: not adopted: element playback shelved (the owner, 12-15), kept on its branch (`codecs.md`) | the owner: archive on its branch, close |
| 570 | release-v0 | 3/147 | Telemetry ADR §9: keeping every report, a design (nothing built) | carried: waits: "the owner reads it first" (REPORT-STORAGE-DESIGN-REVIEW) | owner reads ADR §9 |
| 576 | migration-official | R | network-change.md: what a network change costs, a reconnect against a  | in the release: head an ancestor of release-v0 (was: in release: ancestor) | close |
| 577 | migration-official | R | Connection migration by platform at today's versions (documents only) | in the release: head an ancestor of release-v0 (was: in release: ancestor) | close |
| 579 | migration-official | R | migration-mechanics.md: what a migrated connection keeps, by mechanism | in the release: head an ancestor of release-v0 (was: in release: ancestor) | close |
| 581 | app-shell-options | R | docs/native: the app shell's two unknowns, read in Chromium and WebKit | in the release: head an ancestor of release-v0 (was: in release: ancestor) | close |
| 586 | migration-official | R | The phone's cells with S: the fetch arm, S's phone mode, the outcome r | in the release: head an ancestor of release-v0 (was: in release: ancestor (via LAB-TOOLS-GATHER, PR 601)) | close |
| 590 | network-change-split-tools | R | Phone driver for the split page: switches.py, the page's pace=, a dry  | in the release: head an ancestor of release-v0 (was: in release: ancestor) | close |
| 602 | lab-tools | 38/59 | Network-change options: act only on a new network; follow=failure's re | carried: in release: its reviewed commit ecd39bce5 is an ancestor of release-v0 (via #624) | none; close the PR |
| 603 | release-v0 | 1164/3764 | transport: pre-register the exact frames under loss at mobile round tr | carried: in release: exact-frames-under-loss.md 314/316 lines, lab/htj2k-transports there; lab-get server path left out (#624 body) | owner: lab-get server path in or out |
| 605 | release-v0 | 165/225 | DEFECT-HUNT: eleven defects, each held by a failing test | carried: replaced by #620, #621, #636: their fix merges are in release-v0 (GATHER-READY-2: "nothing more to take") | close the PR |
| 606 | phone-viewer-driver | R | Phone cell: HTJ2K decode by size and C9's shared against transferred f | in the release: head an ancestor of release-v0 (was: in release: ancestor of release-v0) | close |
| 609 | server-port-change-window-review | R | The port-only change on a real [::] socket: IPv4-mapped and IPv6 clien | in the release: head an ancestor of release-v0 (was: in release: ancestor; only its one-run workflow stays on the) | close |
| 614 | lab-tools | R | Phone driver: switches timed from the page's ready, a seeded offset pe | in the release: head an ancestor of release-v0 (was: in release: ancestor of release-v0) | close |
| 615 | lab-tools | R | switch-client: the phone harness for native reconnect against migratio | in the release: head an ancestor of release-v0 (was: in release: ancestor of release-v0) | close |
| 617 | lab-tools | R | Emulator network-switch pilot: fails at Wi-Fi's return | in the release: head an ancestor of release-v0 (was: in release: ancestor; its one-run workflow kept at its commi) | close |
| 618 | app-shell-probe | R | app-shell-probe on an Android emulator: functional checks, behaviour o | in the release: head an ancestor of release-v0 (was: in release: ancestor; workflow kept at its commit) | close |
| 624 | release-gather-product | R | Lab tools and studies of 12-22, gathered over the product's gather | in the release: head an ancestor of release-v0 (was: in release: ancestor (merged at the owner's word 12-22)) | close |
| 626 | emulator-pilot | R | Emulator: switch cell with mobile data's always-on off; switch event o | in the release: head an ancestor of release-v0 (was: in release: ancestor of release-v0) | close |
| 627 | release-gather-studies | R | Phone short sittings: the lab page over https, the viewer across a swi | in the release: head an ancestor of release-v0 (was: in release: ancestor (merged at the owner's word)) | close |
| 628 | emulator-data-off | R | HTTP/3 fetch across a Wi-Fi switch on the Android emulator | in the release: head an ancestor of release-v0 (was: in release: ancestor of release-v0) | close |
| 630 | release-gather-studies | R | Native parts without a bridge: where the boundary can sit (survey) | in the release: head an ancestor of release-v0 (was: in release: ancestor of release-v0) | close |
| 632 | htj2k-transports | 63/2161 | A jump during a fill: the client stops the fill frames the want droppe | carried: not adopted: #664's §8 rule ended DROP, "stop is not proposed for the product's viewer" (keep-ahead-depth.md) | close with its stack (654, 664) |
| 633 | release-v0 | 796/4622 | transport: the sent-bytes ratio, and whose the QUIC overflow at 150 ms | carried: in release: sent-bytes.md 256/260 lines, taken as files (GATHER-FIXES list) | close the PR |
| 646 | release-v0 | 76/656 | Decoders with nothing owed: idleDecoderMs and decodersAtStart (lab set | carried: waits: owner's yes to the defaults after a phone session (coordination 12-23 "idle decoders"); page idle-decoders.md absent | STUDY-PAGES-GATHER left out docs/client/evidence/idle-decoders.md (the owner: a row to bring its rows or correct it); owner: run the phone session, choose the defaults |
| 648 | release-v0 | 52/635 | The readers of asked frames: theory, protocol and arms behind lab leve | carried: waits: its runs on three hosts (owner: when the workstation may be idle; what-stays-list names it) | schedule the disk runs (the coordinator) |
| 654 | jump-wait | 0/701 | The jump-wait scroll cost: WT1's 0.28 s traced to a frame sent twice ( | carried: study, kept on its branch: stacked on 632, whose stop was dropped (keep-ahead-depth.md carries it) | close with 632 |
| 657 | release-v0 | 24/160 | Decoders: emscripten 6.0.11 pin with wasmBinary restored, and its inte | carried: in release: emscripten-6-pin.md 93/93 lines taken as files; the pin itself not adopted by its rule | close the PR |
| 658 | sent-bytes | 61/4313 | transport: bbr-delivered, quinn's BBR window from the delivered rate;  | carried: waits: the controller choice T1 (owner; "bbr-delivered stays opt-in"); page the-window-from-the-delivered-rate.md absent | STUDY-PAGES-GATHER left out docs/transport/evidence/a-jump-during-a-fill.md, the-window-from-the-delivered-rate.md (the owner: a row to bring its rows or correct it); rebase off the jump stop after T1 decides |
| 662 | list-connect-worker | R | View: a failed exact connect stops its downloader | in the release: head an ancestor of release-v0 (was: in release: ancestor of release-v0) | close |
| 664 | jump-wait | 1/1268 | The stop on a jump: capped at the keep reach, and checked on the viewe | carried: study, kept on its branch: its DROP verdict is carried by release's keep-ahead-depth.md | close with 632 |
| 667 | sent-bytes-fix | 100/1257 | transport: the server names what an ended fill did not write (fill_end | carried: not adopted: coordination 12-24 "`fill_ended` (PR 667) is off"; RELEASE-GATHER-7 brief "not adopted" | close, or reopen with the messages |
| 669 | release-v0 | 8/22302 | The HTJ2K decoder on a C ABI (not adopted as is: two cells slower beyo | carried: waits: owner's choice, 13.9 KB less against 1-2.5% slower on two sets, or a rerun (GATHER-READY-2 Out) | owner: take it, or order the second run |
| 678 | disk-readers | 0/375 | Disk at scale: what binds first, and what the hosts' runs add | carried: waits: stacked on 648's owed runs and the owner's memory-against-fill choice (GATHER-READY-2 Out) | with 648 |
| 683 | fast-link-design | 1350/4497 | transport: the fast link's stage A run, four kernel-shaped cells on th | carried: in release: fast-link.md 146/147 lines taken as files (GATHER-READY-2 via 697); lab-get left | close the PR |
| 694 | release-v0 | 170/3563 | EXACT-PAUSES-FILL: the view's fill paused while an exact frame is owed | replaced: by #861, merged since (gather 8) | close |
| 695 | exact-pauses-fill | 0/7 | exact-frame-behind-the-fill: the review's wording corrections | carried: replaced by #861: stacked on 694, judged with it | close with 694 |
| 697 | fast-link-run | 1/2 | transport: the transport chosen by the link (theory, no run) | carried: in release: transport-by-link.md 235/235 lines taken as files (GATHER-READY-2) | close the PR |
| 699 | release-gather-fixes | R | Flaky checks: two server tests read through raw QUIC, the telemetry ch | in the release: head an ancestor of release-v0 (was: in release: ancestor of release-v0) | close |
| 700 | first-visit-round-trips | 12/329 | First visit round trips: the HTTP/3 page re-run where TCP pays its own | carried: waits: owner's choice of HTTP/3 for the page, one round trip for a DNS record and nginx HTTP/3 (GATHER-READY-2 Out) | owner: HTTP/3 for the page, yes or no |
| 701 | release-v0 | 568/1437 | Frames over HTTP/3: the options, and an emulator cell on the product's | carried: in release: frames-over-http3.md 181/183 and its rows taken as files; lab-get server change left | phone cell first (FETCH-FILL-PHONE-TOOLS) |
| 702 | release-v0 | 7/1222 | On demand past the decoder's rate: three options measured on the viewe | carried: not adopted: owner 12-23 13:45 "PR 702 parked; it comes back when on demand is a goal" | none until on demand is a goal (the owner) |
| 703 | fast-link-run | 5/1361 | late-quic-start: the late QUIC start is bbr's ProbeRtt at the first ac | carried: replaced by #785 (clock-at-start patch, via #739, #744), which waits for controller choice T1 (D5) | with #785 after T1 |
| 704 | first-visit-h3-fair | 8/309 | First visit round trips on the product viewer (HTTP/3 with the record, | carried: waits: owner's HTTP/3-for-the-page choice, stacked on 700 (GATHER-READY-2 Out) | with 700 |
| 705 | disk-fills-first | 40/139 | Server: --fill-one-buffer lab lever and the fill stage's F1 arm | carried: waits: stacked on 678/648, the disk runs and the owner's memory-against-fill choice | with 648 |
| 707 | app-frameworks | R | App: the viewer in a phone app, its ways from zero | in the release: head an ancestor of release-v0 (was: waits: owner's D10 yes, "merge PRs 758, 707, ... into their ) | close |
| 710 | app-options | R | docs/native/design.md: a loopback relay listens on the address the pag | in the release: head an ancestor of release-v0 (was: in release: ancestor of release-v0) | close |
| 715 | apple-network-change | R | Short drops: what each browser does with one, measured on macOS runner | in the release: head an ancestor of release-v0 (was: in release: ancestor of release-v0) | close |
| 716 | release-v0 | 939/1217 | Viewer in an app shell: the shipped page in WKWebView and an Android W | carried: in release: viewer-in-app-shell.md 222/222 taken as files; product code change left by design | close the PR |
| 717 | app-shell-probe | R | app-shell-probe: the echo on 127.0.0.1, buttons clear of the title bar | in the release: head an ancestor of release-v0 (was: in release: ancestor of release-v0) | close |
| 718 | policer-cause | 0/1679 | POLICER-BUNDLES: the host's policer drops bundles; no loss to HTTP/2 b | carried: waits: owner's choice which policer/h2-arm lab stack is kept (GATHER-READY-2 Out); unsure: no later row asks | owner: keep the policer-cause stack or close |
| 719 | policer-cause-doc | 3/116 | h3-fetch.md: bundles behind the host's policer (POLICER-BUNDLES's sect | carried: waits: same owner's lab-stack choice as 718; release h3-fetch.md lacks it (3/116) | with 718 |
| 721 | short-drops | R | The viewer after a short drop: Chrome and Safari, the re-dial measured | in the release: head an ancestor of release-v0 (was: in release: ancestor of release-v0) | close |
| 722 | h2-arm-build | 7/169 | lab/host/egress-profile: policer-10 judges each datagram on arrival | carried: waits: owner's merge into claude/h2-arm-build, then lab host profile reinstall (its row) | owner: merge, reinstall the profile |
| 723 | fast-link-run | 4905/12455 | transport: each transport under each controller, measured (tcp-control | carried: in release: tcp-controllers.md and lab/tcp-controllers taken as files (GATHER-READY-2) | close the PR |
| 724 | release-v0 | 21/106 | server: the WebSocket's sockets on bbr (--ws-congestion), read back in | carried: waits: controller choice T1, RELEASE-GATHER-7 brief "724 (another switch, waits for the same)" | owner: decide T1, then gather it |
| 725 | viewer-across-drops | R | Re-dial after a short drop: tries start redialMs apart (Chrome R+1.1 s | in the release: head an ancestor of release-v0 (was: in release: ancestor of release-v0) | close |
| 726 | viewer-across-drops | R | Safari's viewer stepped on demand: the page's workers are held after t | in the release: head an ancestor of release-v0 (was: in release: ancestor (with #731)) | close |
| 729 | redial-after-drop-fix | 4/809 | The dial crossing the restore over 1–5 s losses: measured, Chrome's ow | carried: study: redial-after-a-drop.md §5 and its design.md line absent from release; base in release | carry §5 and the design line into release docs |
| 730 | frames-over-http3-design | 7/55130 | fetch-fill phone cell: protocol, driver, emulator dry run | carried: waits: the owner's phone sitting (PHONE-SITTING-3-SHEET lists it); #863 builds on it | run at the owner's phone sitting |
| 731 | safari-stepping-stall | R | Safari's view worker: the hand-off holds it; repaint after a restored  | in the release: head an ancestor of release-v0 (was: in release: head is an ancestor of release-v0) | close |
| 732 | tcp-controllers | 111/641 | lab: the server's own WebSocket controller on a cubic host, measured ( | carried: study, kept on its branch: tcp-controllers.md §12.1 results are in release; rig waits #724's controller choice | keep until the controller choice (T1) (the owner) |
| 733 | first-visit-h3-viewer | 14/302 | First visit, the port's lookup: a dns-prefetch to 4433 ties UDP 443 on | carried: study, kept on its branch: release ARCHITECTURE.md and deploy-from-zero.md carry −0.98; #737 builds it in 854 | close once 854 merges |
| 735 | viewer-in-app-shell | 628/1288 | Viewer without a socket between page and app: scheme, messages, shared | carried: study, kept on its branch: viewer-without-socket.md already in release; carrier code is app-branch work (854 excludes) | keep with the app line |
| 736 | release-v0 | 12/60 | Start loss: a first dial lost before its open is re-dialled | carried: in release: aFailedFirstDialIsTriedAsARedialIs in client/contract/dispatch-rig.ts (854's body) | close as already in release |
| 739 | wt-start-mode | 4/620 | late-quic-start: BBR's ProbeRtt clock at the connection's start, lab o | carried: replaced by #785: the release patch carries this clock and both studies' tests | close when #785 is decided |
| 742 | safari-paint-hold | 3/3437 | Safari's hold read in WebKit's source and Safari's stacks: an unanswer | carried: waits: owner's choice of #796 form A or B (D2); 742 is an ancestor of #796 | decide with #796 |
| 744 | wt-start-probe-rtt | 0/1196 | late-quic-start §13: why BBR's window stays small with the ProbeRtt cl | carried: replaced by #785: "PR 744's form" with the first-sample clause (BBR-START-FOR-RELEASE) | close when #785 is decided |
| 745 | switch-wait-first-ask | 10/323 | Switch client: read phone.py's rows by the first-ask rule | carried: waits: owner's phone sitting 3 (NATIVE-FIRST-VERSION-PHONE-ARM reads its rows with it); base in release | merge when the sitting's rows arrive |
| 747 | exact-pauses-fill | 358/1866 | One connection for both series: the trial (lab stand-in), refuted agai | carried: replaced by #861: carries one-connection-for-both-series.md and the one-downloader build | close when #861 merges |
| 750 | release-gather-2 | R | Wire asks trimmed (#687) onto the 12-23 gather, the goodbye kept | in the release: head an ancestor of release-v0 (was: in release: head is an ancestor of release-v0) | close |
| 751 | release-gather-2 | R | The page messages trim (PR 684) onto the 12-23 gather | in the release: head an ancestor of release-v0 (was: in release: head is an ancestor of release-v0) | close |
| 752 | release-gather-2 | R | app-shell-probe: the loopback and title-bar fix (#717) onto the gather | in the release: head an ancestor of release-v0 (was: in release: head is an ancestor of release-v0) | close |
| 753 | release-v0 | 0/264 | native: the first version across a network change (theory, a pre-regis | carried: study: docs/native/evidence/first-version.md absent from release; base of the #768–#860 native stack | STUDY-PAGES-GATHER left out docs/native/evidence/first-version.md (the owner: a row to bring its rows or correct it); unsure: whether release docs or the app line take it |
| 754 | app-trial-no-socket | 21/1951 | Viewer over its own WebTransport in a phone's web view: every pass on  | carried: not adopted: owner 12-23, "cannot move a connection, so it decides nothing for the goal" | keep the page on its branch or close (the owner) |
| 755 | release-v0 | 0/207 | docs/server: the server's load by transport, the WebSocket on BBR as t | carried: study: docs/server/evidence/load-by-transport.md absent from release; results in #777 | merge #777 into it, then into release docs |
| 757 | release-wire-asks-trim | 0/6 | Lab relay: the opening ask is fill:A-B only, as the server reads it | carried: waits: owner's yes to SIMPLIFY-NOW (held); what-stays-list item 18 names it | merge if SIMPLIFY-NOW gets its yes |
| 758 | deploy-from-zero | 636/750 | By hand: the server's image beside a host's own nginx, each step check | carried: waits: owner's D10 yes (TO-DECIDE-12-24); earlier commits in release via gather-5 | merge f5435574f after the owner's yes |
| 760 | release-gather-2 | R | Viewer check: read the strip once it shows the asked frames ready | in the release: head an ancestor of release-v0 (was: in release: head is an ancestor of release-v0) | close |
| 761 | one-connection-trial | 290/295 | One downloader: why it counted more lines, and one bundle as the desig | carried: replaced by #861: carries one-downloader-design.md; owner's yes 12-24 to EXACT-OWN-FILE-BUILD | close when #861 merges |
| 762 | native-first-version | 0/489 | native: reconnect first or move first, the switch cases weighed (theor | carried: waits: owner's D10 yes (into native-first-version); release's reconnect-only-cases.md builds on it | STUDY-PAGES-GATHER left out docs/native/evidence/switch-cases.md, switches-how-often.md (the owner: a row to bring its rows or correct it); merge with the native stack |
| 763 | release-v0 | 0/435 | The client-server messages: a proposal (docs only) | carried: waits: owner's D6 (TO-DECIDE-12-24); continued by #826, #856, #839 | owner answers D6 |
| 764 | app-trial-no-socket | 0/280 | Viewer on iOS 27's named buffers: not run, no iOS 27 simulator on the  | carried: waits: APP-TRIAL-NAMED-BUFFER-REVIEW (pending) and an iOS 27 runner image | run its review; rerun when iOS 27 exists (the coordinator) |
| 767 | wt-start-window-read | 0/167 | late-quic-start §18: the shaper's drop count is of GSO sends, not pack | carried: study: correction to docs/rig-limits.md and fast-link.md absent from release and #785 | port the rig-limits.md paragraph to release (the coordinator) |
| 768 | native-first-version | 53/22269 | native: the first version's trial, emulated (P3-P5 hold; P1 and P2's f | carried: study: docs/native/evidence/first-version-trial.md absent from release; stacked on #753 | judge with #753 |
| 771 | one-connection-trial | 555/6791 | E, the exact frames as further indexes: its trial (fails J1 against th | carried: replaced by #861: carries exact-frames-as-further-indexes.md and builds E for the release | close when #861 merges |
| 775 | native-first-version-trial | 2/49252 | native: a new connection's BBR no longer enters ProbeRtt at its start  | carried: replaced by #785: same cause, the clock-at-start patch for release; #785 waits T1 | close when #785 is decided |
| 776 | app-trial-no-socket | 765/4093 | Paint under the page: the viewer's controls over the native painter (i | carried: waits: PAINT-UNDER-PAGE-ANDROID (started) builds on its branch; app branch, out of 854 | keep with the app line |
| 777 | native-load-baseline | 54/2616 | Load by transport: the run (driver, workflow, rows, §7 results) | carried: study: load-by-transport.md §7 absent from release; cited by the app's routes-compared.md | STUDY-PAGES-GATHER left out docs/server/evidence/load-by-transport.md (777 holds 755) (the owner: a row to bring its rows or correct it); merge into #755, then into release docs |
| 778 | native-first-version-trial | 2/65227 | native: nearby's depth, the floor from theory and an interleaved emula | carried: study: its first-version-trial.md section absent from release; stacked on #768 and #753 | judge with #753 |
| 780 | one-downloader-trial | 62/1859 | The exact stream stopped on leaving its slice (PRS): built under a lab | carried: not adopted: owner chose E over PRS (D7; EXACT-OWN-FILE-BUILD, owner's yes 12-24) | close; page stays on its branch |
| 785 | release-v0 | 3/502 | quinn-proto: BBR's min-RTT clock from the connection's start, for the  | carried: waits: the controller choice T1 (D5 "PR 785 waits for T1"; 854 left it out) | STUDY-PAGES-GATHER left out docs/transport/evidence/bbr-clock-at-start.md (the owner: a row to bring its rows or correct it); decide T1 |
| 788 | native-nearby-depth | 64/17423 | native: the seven shared switch parts in client/native, checked on the | carried: study: shared-switch-parts.md absent; unsure: native stack has no route to release, TO-DECIDE says nothing owed | name the native stack's route to release |
| 793 | main-by-pr | R | gate: one always-made check, gate-passed, for the ruleset to require | in the release: head an ancestor of release-v0 (was: in 854: ancestor (43ffb8118)) | close |
| 794 | release-gather-5 | 0/231 | Proposal: the next simplifications, read from the code (one page, noth | carried: waits: owner's D10 yes and the receipt's words (TO-DECIDE-12-24) | 1047 carries docs/proposals/next-simplifications.md; owner answers D10 |
| 796 | release-v0 | 527/5063 | paint: the bitmap hand-off, measured on the release in Safari and Chro | carried: waits: owner's choice of form A (82eddc317) or B (D2; 854 "a form to choose") | owner picks form A or B |
| 799 | release-v0 | 27/19583 | Nearby: the memory window in frames at every group length | carried: not adopted: owner 12-24 (queue l.6762); fill-once fix taken alone as #822 | close; #822 carries f04c01ae3 |
| 806 | app-options | 0/716 | A network change with a frame on the wire: the port, the WebView's HTT | carried: waits: owner's D10 yes (into claude/app-options); app branch, out of 854 | owner answers D10 |
| 809 | nearby-strip-design | 0/627 | A play under nearby against its decode rate: decode-bound, measured on | carried: study: docs/client/evidence/play-outruns-decode.md absent; base #799 not adopted | move the page onto release docs (the coordinator) |
| 812 | release-v0 | 88/929 | The want on the wire: built under a lab key, counted and measured (lab | carried: waits: owner's D6 "C stays withdrawn / reopens"; continued by #826, #850, #859 | owner answers D6 |
| 818 | reports-in-server-build | 0/0 | deploy/BY-HAND.md: the server keeps the visit reports, as compose does | carried: in release: merged via #795 (c5089e005 "holds 818"); only a later status-line commit is missing | close as carried by #795 |
| 819 | server-bound-address | R | server tests: bind port 0 and dial the port read back | in the release: head an ancestor of release-v0 (was: in 854: ancestor at 24da600da; stacked on #817, same fate) | close |
| 823 | app-options | R | App: the native decision, step by step | in the release: head an ancestor of release-v0 (was: study: docs/app/decision.md, absent from release; app stack ) | close |
| 826 | ideal-protocol | 3035/4704 | The messages judged by our own metrics, the list written out, an advoc | carried: study: docs/design/protocol-metrics.md; the list itself not adopted (WANTED-LIST-IN-PRODUCT: "today's messages stay") | STUDY-PAGES-GATHER left out docs/design/protocol-metrics.md (the owner: a row to bring its rows or correct it); keep with #763 as the messages' study |
| 829 | native-shared-switch-parts | 0/65 | native: the phone's D1 is the first version's make-before-break; its b | carried: waits: the owner's phone sitting; stacked on #788 (native switch parts), not in release | judge with #788 at the phone sitting |
| 831 | app-options | R | App: how computers are served (theory) | in the release: head an ancestor of release-v0 (was: study: docs/app/evidence/app-on-computers.md, absent from re) | close |
| 832 | app-options | R | App: where memory, processor and battery go by route, in theory | in the release: head an ancestor of release-v0 (was: study: docs/app/evidence/resources-by-route.md; ancestor of ) | close |
| 833 | one-downloader-trial | 171/636 | E from two files: the exact series in its own file, named by ?exact= | carried: replaced by #861: DOWNLOADER-FINAL-CHECK ported this design there (19 of 26 code lines found) | close when #861 merges |
| 834 | native-first-version-phone-arm | 6/13324 | switch-client: the phone's keep-alive arm E-os-ka and its build | carried: not adopted: keep-alive arm dropped from the phone sitting; its review says that decision stands | keep on its branch with the #788 stack |
| 835 | app-network-callback-times | R | callback_times.py: the review fix (a loss heard before the line, the l | in the release: head an ancestor of release-v0 (was: in 854: ancestor at 2d71722db; stacked on #830, same fate) | close |
| 836 | app-trial-compose | 0/3 | Compose trial: the store bounded at the page's 256 MiB | carried: study, kept on its branch: lab trial fix; its result is in #837's client-cost-emulated.md | land with #837 in the app stack |
| 837 | app-client-cost | 6/115 | App's cost: launch ticks counted, ratios re-derived, K's link correcte | carried: waits: APP-CLIENT-COST-EMULATED-REVIEW (pending, not started), the review of its base app-client-cost | after that review, with the app stack |
| 838 | app-options | R | docs/app: every need of the page against every app route | in the release: head an ancestor of release-v0 (was: study: docs/app/evidence/features-by-route.md; app stack on ) | close |
| 840 | messages-by-metrics | 1/176 | protocol-metrics §4: the ask depth by the link, measured | carried: study, kept on its branch: carried by #839's docs/client/evidence/ask-depth-by-link.md; stacked on #826 | keep with #826 |
| 841 | release-v0 | 0/79 | docs/native: why the iOS app's page shares no memory, and the ways to  | carried: waits: IOS-PAGE-THREADS-FIX held, "not run unless the owner asks for a threaded decoder" | owner says whether a threaded decoder is wanted |
| 842 | exact-own-file | 80/206 | One downloader's dial: ?exact= from the view's metadata, no fetch befo | carried: replaced by #861: pair.js and series_tree.rs lines found there (20 of 23) | close when #861 merges |
| 844 | release-v0 | G | The page inside an app on a phone: the kit, the commands, the pre-regi | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 845 | native-keep-alive-arm | 0/12061 | Keep-alive cell on the netem emulation: C0 moved by itself, no arm joi | carried: study, kept on its branch: client-keep-alive-netem.md backs #834's dropped arm; #788 stack | keep with the #788 stack |
| 846 | exact-own-file-dial | 72/78 | A paired view's re-dials and WebSocket sessions read the exact file | carried: replaced by #861: downloader and server lines found there (231 of 303) | close when #861 merges |
| 848 | app-options | R | App routes with no link inside the app, against the page kept with its | in the release: head an ancestor of release-v0 (was: study: docs/app/evidence/routes-without-a-link.md; holds #82) | close |
| 850 | messages-by-metrics | 0/249 | want-on-the-wire: why today's messages land in fours on r150 | carried: study, kept on its branch: a lab mechanism with no product change; stacked on #826 | keep with #826 |
| 851 | release-v0 | 0/36 | What the product carries that only the lab uses (a census) | carried: waits: SIMPLIFY-NOW held for the owner's yes; 854: "not to be added, per the brief" | owner's yes to the removals |
| 852 | exact-own-file | 57/58 | An ask no longer waits behind the fill's stream headers (quinn-proto p | carried: replaced by #861: its patch and ask-behind-fill-headers.md are there (176 of 192 lines) | close when #861 merges |
| 853 | app-routes-without-link | R | App routes §7: every way the page and a native part talk, and messages | in the release: head an ancestor of release-v0 (was: study: the app pages' §7; app stack on #848) | close |
| 855 | ios-page-threads | 31/493 | iOS page threads: the run on iOS 26.5 and 27.2 (W1, W2, W4) | carried: waits: same as #841, its base; IOS-PAGE-THREADS-FIX held for the owner's ask | owner says whether a threaded decoder is wanted |
| 856 | messages-by-metrics | 129/839 | The list unheld against today's messages at their best (lab) | carried: study: docs/design/evidence/list-without-a-hold.md, the evidence for why the list is not taken | carry its verdict into the release's protocol docs (the coordinator) |
| 857 | release-v0 | 363/3279 | 0-RTT's three server changes, built and counted (not to be merged by i | study, kept on its branch: zero-rtt-server-cost.md, ready 6b0f1524d; code "not to be merged by itself"; page not cited | the owner: 0-RTT in or out (ZERO-RTT-GATED's Result); out: archive on its branch, close |
| 859 | pace-in-fours | 0/124 | want-on-the-wire: r150's fours under bbr-bound | carried: study, kept on its branch: a lab mechanism; stacked on #850 and #826 | keep with #850 |
| 860 | native-keep-alive-late-route | 4/7450 | C0 fill on Wi-Fi lost: the server BBR patch moves it (do not merge bef | carried: waits: the owner's phone sitting; stacked on #845 (#788 stack) | judge with #788 at the phone sitting |
| 863 | fetch-fill-phone-tools | 24/14393 | The phone cell in the app's web view: protocol, tools, emulator dry ru | carried: waits: the owner's phone sitting; stacked on #730 (fetch-fill phone tools) | judge with #730 at the phone sitting |
| 864 | page-native-channels | R | Every channel inside a native app: app language, core, screen | in the release: head an ancestor of release-v0 (was: study: docs/app/evidence/channels-native-code.md; ancestor o) | close |
| 865 | page-native-channels | R | Every channel in the cross-platform frameworks | in the release: head an ancestor of release-v0 (was: study: docs/app/evidence/channels-cross-platform.md; ancesto) | close |
| 866 | page-native-channels | R | Our logic in a script engine with no web view: every engine, client/ b | in the release: head an ancestor of release-v0 (was: study: docs/app/evidence/engine-without-web-view.md; ancesto) | close |
| 867 | page-native-channels | R | App routes searched wide: other engines, installed web apps, drawing l | in the release: head an ancestor of release-v0 (was: study: docs/app/evidence/routes-wide-search.md; ancestor of ) | close |
| 868 | page-native-channels | R | Every app route by every channel, joined, and what it changes in the o | in the release: head an ancestor of release-v0 (was: study: the joined docs/app channel pages; app stack on #853) | close |
| 870 | page-native-channels | R | Port to worker: a native part's messages to our worker, emulator and s | in the release: head an ancestor of release-v0 (via 877) | close |
| 871 | app-trial-paint-under-page | 3/2657 | Paint under the page on Android: outcome A on the emulator, as on iOS | app: for the app routes session | the app routes session |
| 875 | page-native-channels | 0/173 | Channels on computers: every desktop shell's channels, and which share | app: for the app routes session | the app routes session |
| 876 | release-v0 | 73/714 | What the tests reach of the code no reader's run reached | study the release cites not: what-the-tests-reach.md (cited by what-the-page-shows-on-failure.md) and five tests; no blocker | 1047 carries docs/what-the-tests-reach.md; its tests: a gather row (the coordinator; none names them yet) |
| 878 | channels-joined | 0/126 | Valdi's custom view and Skip's ComposeView, read for our GPU painter | app: for the app routes session | the app routes session |
| 879 | release-v0 | 0/121729 | Arm decode: native exact decoding with and without SIMD kernels, on Ar | study, kept on its branch: arm-native-simd.md; reviewed; not cited by the release | the owner: ARM-DECODE-SIMD-FIX-REVIEW's question (Arm fast paths in the app routes' price); then the coordinator's gather row or archive on its branch, close |
| 880 | release-v0 | 7/4900 | Plan parity: the Rust client's plan against the browser's, a rig and i | study, kept on its branch: plan-parity.md; reviewed; not cited by the release | a gather row for reviewed studies the release does not cite (the coordinator; none names it yet) |
| 881 | channels-joined | 0/251 | App: one real iPhone without owning one | app: for the app routes session | the app routes session |
| 882 | plan-parity-rust | 0/772 | plan parity review: three cases of the review's own, and the loss past | study, kept on its branch: plan-parity.md, its review fix; reviewed; not cited by the release | a gather row for reviewed studies the release does not cite (the coordinator; none names it yet) |
| 883 | release-v0 | G | The page's failures, tested: what a reader sees when a frame, its chec | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 884 | arm-decode-simd | 0/60690 | Arm decode review: a third run, recomputed | study, kept on its branch: arm-native-simd.md, its review fix; reviewed; not cited by the release | the owner: ARM-DECODE-SIMD-FIX-REVIEW's question (Arm fast paths in the app routes' price); then the coordinator's gather row or archive on its branch, close |
| 885 | release-v0 | 4/1203 | Swift screens over the Rust core, against the Compose trial (iOS simul | app: for the app routes session | the app routes session |
| 886 | release-v0 | 0/1 | lab: the switch test's bound less its two millisecond roundings | forgotten: lab: the switch test bound, no blocker, lab gate green; no gather names it; no reader gain | a gather row (the coordinator; RELEASE-GATHER-14 did not name it, none names it yet) |
| 888 | app-features-by-route | 0/163 | app: the product's features by route, our own transport | app: for the app routes session | the app routes session |
| 889 | channels-joined | 0/201 | App: can the app be Rust completely (read) | app: for the app routes session | the app routes session |
| 890 | release-v0 | G | Native gain on Android: the page as shipped against our Rust transport | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 891 | messages-by-metrics | 6234/9907 | The bounded list's trial: pre-registered, R and LR built, run; L refut | study, kept on its branch: the list studies (list-bounded stack); reviewed | with the list: DEPLOY-WITH-LIST |
| 896 | app-shell-phone-cell | 1/22610 | The iPhone cell's kit: the table, the sitting, the reader, the command | app: for the app routes session | the app routes session |
| 897 | release-v0 | 151/3750 | lab: the viewer's paint steps in a macOS app's WKWebView, beside Safar | study, kept on its branch: the WKWebView paint steps; reviewed; not cited by the release | a gather row for reviewed studies the release does not cite (the coordinator; none names it yet) |
| 898 | release-v0 | G | A computer on Wi-Fi: what a native QUIC client gives that a browser's  | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 900 | release-v0 | 54/7210 | Native transport arms: our QUIC against standard HTTP/3, HTTP/2 and We | study, kept on its branch: native-transport-arms.md; reviewed; not cited by the release | a gather row for reviewed studies the release does not cite (the coordinator; none names it yet) |
| 901 | release-v0 | 0/7665 | The viewer as an app in Rust alone, on an emulator and a simulator | app: for the app routes session | the app routes session |
| 902 | release-v0 | G | Docs: three pages corrected by the client's gain-or-trade reading | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 903 | release-v0 | G | The page's failures read right: words, frames from 1, a fill that ends | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 905 | release-v0 | G | Simplify the build and deploy: eight of the owner's yeses from the wha | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 906 | paint-under-page-android | 0/11902 | Under the page, whole: the release's viewer over the app's view (Andro | app: for the app routes session | the app routes session |
| 907 | release-v0 | 31/13527 | Our own QUIC client across a network change on macOS runners: the moni | study, kept on its branch: native-change-on-apple.md; reviewed; not cited by the release | the owner: NATIVE-CHANGE-ON-APPLE-SEND-ERROR-REVIEW's question (a cell that cuts mid-frame); then the coordinator's gather row |
| 909 | app-docs-gather | 0/12 | The page through our proxy: the page untouched, its bytes on our QUIC | app: for the app routes session | the app routes session |
| 911 | release-v0 | G | Decoder threads lab-only: lab/decode-threads/loader.js, the product op | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 913 | release-v0 | G | The browser under test by its package: DevTools reached only as the br | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 914 | release-v0 | G | lab: the emulator scripts take the browser from devtools.py; tests of  | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 915 | release-v0 | G | The initial window's words: bbr's 240 000 B start, the 38 400 proposal | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 916 | release-v0 | G | The finger's slice distance: its phone cell, pre-registered | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 917 | release-v0 | G | Keep-alive on a phone: re-scoped onto the native client (Chromium ping | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 918 | release-v0 | G | Admission: bound one address only once half of the bound in all is tak | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 919 | release-v0 | G | Visit report schema 7: whether each step's frame was held, in the open | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 920 | under-page-whole | 0/10585 | Under the page, whole: dial again at the system's news of a new networ | app: for the app routes session | the app routes session |
| 921 | release-v0 | G | The page dials at a change to a new network while its session is open | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 922 | release-v0 | G | Receive cost on a computer: Chrome against a quinn client at its best, | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 923 | app-docs-gather | 0/53 | Leanest link on the iPhone: no way skips the page's main thread; the s | app: for the app routes session | the app routes session |
| 924 | release-v0 | G | Safari and iPhone: online and a return from away count as a network sw | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 925 | release-v0 | 52/8750 | native-transport-change: the platform's clients at a Wi-Fi loss on the | study, kept on its branch: native-transport-arms.md §12 (B1 went to SWITCH-CLIENT-KEEP-ON-LOST); reviewed; not cited by the release | a gather row for reviewed studies the release does not cite (the coordinator; none names it yet) |
| 927 | release-v0 | G | finger-scroll.md §6: targets clear of the series' ends, shared by the  | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 928 | release-v0 | 34/3066 | Viewer scroll hold on iOS: the empty-page control and the page's callb | app: for the app routes session | the app routes session |
| 929 | rust-app-trial | 0/824 | The Rust app's drag on Android: the back gesture, kept from it | app: for the app routes session | the app routes session |
| 930 | release-v0 | G | Page: a refusal before the picture and a missing pair, seen on a phone | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 931 | app-docs-gather | 0/993 | Every copy of a frame from the socket to the screen, each priced | app: for the app routes session | the app routes session |
| 932 | release-v0 | G | Native client: keep-alive every 15 s, so a long read keeps its session | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 934 | native-change-on-apple | 13/15758 | native-change-on-apple: the failed send as the word — both arms keep 6 | study, kept on its branch: native-change-on-apple.md, its fix; reviewed; not cited by the release | the owner: NATIVE-CHANGE-ON-APPLE-SEND-ERROR-REVIEW's question (a cell that cuts mid-frame); then the coordinator's gather row |
| 935 | release-v0 | G | docs/transport: which QUIC stack the server runs (theory) | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 936 | release-v0 | 0/375 | The page's ask order, pinned by tests; what a newest-first server woul | forgotten: ask-order tests and page, ready 65e9177d2; left out of gathers while under fix; page not cited | a gather row (the coordinator; RELEASE-GATHER-14 did not name it, none names it yet) |
| 937 | list-bounded | 0/9 | write-ahead.md §1: the place between the read and QUIC | study, kept on its branch: the list studies (list-bounded stack); reviewed | with the list: DEPLOY-WITH-LIST |
| 938 | app-docs-gather | 3/905 | Android trials: native libraries built for 16 KB pages, checked in eve | app: for the app routes session | the app routes session |
| 939 | release-v0 | G | The congestion controllers by their code: quinn, noq and seven stacks  | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 941 | release-v0 | G | The congestion controllers from their specifications (theory) | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 942 | disk-readers | 0/803 | Asked-frame readers: the forced regime on two standard runners | waiting: disk readers, stacked on 648; reviewed | with 648 (its runs) |
| 943 | rust-app-drag | 0/522 | lab/rust-app: the slider takes the release's position (a fast flick la | app: for the app routes session | the app routes session |
| 945 | native-first-version-phone-arm | 11/410 | switch-client: a reconnect beside a listed old address asks every owed | waiting: switch-client reconnect stack (native first version); reviewed | STUDY-PAGES-GATHER left out docs/native/evidence/reconnect-after-a-loss.md (the owner: a row to bring its rows or correct it); the native stack's route (owner, D10) |
| 946 | release-v0 | G | Server tests bind again when port 0's UDP number is held on TCP | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 947 | under-page-whole-fix | 0/12119 | Under the page, whole, the second fix: an ask on an ended session dial | app: for the app routes session | the app routes session |
| 948 | rust-app-drag | 0/697 | lab/rust-app: the drags' upright wait, fixed in the app's rows file an | app: for the app routes session | the app routes session |
| 949 | release-v0 | 19/82 | switch-client: a loss after a make-before-break keeps no frame on the  | replaced: by 945: RECONNECT-KEEPS-DEAD-WIFI-REVIEW kept 945 and superseded this branch | close |
| 950 | controllers-by-spec | G | Transport: the links, what the product needs of a controller, and the  | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 951 | list-bounded | 27/1779 | The want message at every gesture: whole, new only, less arriving, aga | study, kept on its branch: the list studies (list-bounded stack); reviewed | with the list: DEPLOY-WITH-LIST |
| 952 | viewer-scroll-hold-fix | 0/542 | Worker port wait on iOS: the port slower in every pair, within its noi | app: for the app routes session | the app routes session |
| 953 | under-page-whole-fix-2 | 0/18269 | Under the page, whole: each dial beside the view's loop | app: for the app routes session | the app routes session |
| 955 | controllers-by-spec | G | Controllers: one shaped-lab run beside the specifications, BBRv3 on ap | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 956 | under-page-whole-fix-2 | 70/15977 | A restarted server resets the sessions its predecessor held | app: for the app routes session | the app routes session |
| 957 | viewer-scroll-hold-fix | 0/616 | Viewer scroll frames on iOS: the picture against the page's frame loop | app: for the app routes session | the app routes session |
| 958 | release-v0 | G | The loss bound against a Chrome reader that drops on loopback: measure | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 959 | release-v0 | 3/63 | server: cubic-restart the default controller again, bbr a flag (the ow | waiting: cubic-restart the default; ready 50aacdd88; carried in 1021 | RELEASE-NEXT-WHOLE, then the owner |
| 960 | release-v0 | G | Reordering on quinn: how often, what it costs, what the server can set | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 961 | paint-under-page-android | 16/908 | Paint under the page: the phone's kit (one APK, both arms, the step ti | app: for the app routes session | the app routes session |
| 962 | release-v0 | G | Links from open recordings: LTE and 5G traces for the relay, and the r | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 963 | release-v0 | G | Controller candidate in the lab: cubic-classify-bound under lab-levers | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 964 | release-v0 | G | controller-tests: K1 and K2 on recorded links, cubic-restart against b | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 965 | release-v0 | G | Sitting C's tools: the CC trace's round trip and in-flight at send, th | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 966 | page-kept-whole | 7/2977 | page-whole-android: the page kept whole, built once on Android (lab tr | app: for the app routes session | the app routes session |
| 967 | ring-fewer-notices | 0/783 | Rust client drain: the carrier's endpoint off the readers' runtime, or | study, kept on its branch: rust-client-drain.md; reviewed; not cited by the release | a gather row for reviewed studies the release does not cite (the coordinator; none names it yet) |
| 968 | reconnect-keeps-dead-wifi | 5/125296 | RECONNECT-MOVE-BY-CASE: reconnect against move by kind of change (emul | waiting: switch-client reconnect stack (native first version); reviewed | the native stack's route (owner, D10) |
| 969 | release-v0 | G | How the app's relay names its series: a proposal | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 970 | page-kept-whole | 4/1206 | The page kept whole: the app away and back (§8) | app: for the app routes session | the app routes session |
| 971 | ring-fewer-notices | 0/2074 | Links phone kit: the S23 sitting, one resumable command, its table, a  | app: for the app routes session | the app routes session |
| 972 | release-v0 | G | Gather 11: the page's failures read right, one decoding thread, admiss | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 973 | release-v0 | G | controller-tests K3: the candidate on recorded links, iid loss and a p | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 974 | page-whole-android | 0/714 | page-whole-iphone: the page kept whole on iOS, from Android's Rust lib | app: for the app routes session | the app routes session |
| 975 | release-v0 | G | The controller and link studies gathered, with their reviews' minors | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 976 | reconnect-move-by-case | 13/17838 | switch-client: a connection closed with frames owed re-dials | waiting: switch-client reconnect stack (native first version); reviewed | the native stack's route (owner, D10) |
| 977 | page-whole-android | 3/5628 | Viewer: a transport file's app client is obeyed without WebTransport | app: for the app routes session | the app routes session |
| 978 | reconnect-move-by-case | 0/111 | redial: what is owed is dialled for until it comes, never failed after | waiting: switch-client reconnect stack (native first version); reviewed | the native stack's route (owner, D10) |
| 979 | release-v0 | G | downloader: frames owed are dialled for until they come, never failed  | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 980 | disk-readers | 0/1793 | Asked-frame readers: cells admit twice their sessions, a failed cell l | waiting: disk readers, stacked on 648; reviewed | with 648 (its runs) |
| 981 | under-page-whole-dial-aside | 0/8496 | Under the page, whole: a session that fails its first asks is a failed | app: for the app routes session | the app routes session |
| 982 | rust-client-drain | 0/999 | Asked frame under cubic-restart: the Rust client's steps, a third A/B  | study, kept on its branch: asked-frame-under-cubic.md; reviewed; not cited by the release | a gather row for reviewed studies the release does not cite (the coordinator; none names it yet) |
| 983 | link-ring-lean | 0/144 | Lean ring: native library on 16 KB pages | app: for the app routes session | the app routes session |
| 984 | rust-app-trial | 0/143 | All-Rust app: native libraries on 16 KB pages | app: for the app routes session | the app routes session |
| 985 | release-v0 | G | The phone's log holds the app's start: phone_net.py's logcat from the  | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 986 | release-v0 | G | lab/host: probe-page.sh serves the app shell probe's page for W3 | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 987 | release-v0 | G | Frame memory: when reusing a let-go frame's buffer would help a reader | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 988 | release-v0 | G | The server's CPU quota by load: keep 2, raise per host (theory) | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 989 | app-client-without-webtransport | 4/11190 | ios-shell-server-lost: why the series' server stops answering the iOS  | app: for the app routes session | the app routes session |
| 991 | release-v0 | G | A restarted server resets its predecessor's sessions: the keys from th | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 992 | release-v0 | G | The cache's copy of a frame taken once decoded, off the wait for its p | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 993 | list-bounded | 11/1023 | Refill under the small bound: theory and one run (not needed below the | study, kept on its branch: the list studies (list-bounded stack); reviewed | with the list: DEPLOY-WITH-LIST |
| 994 | release-v0 | G | Gather 12: the page dials at a new network, counts a return on iPhone  | inside gather 13: head an ancestor of f85ee6319 | closes once 999 is merged |
| 995 | under-page-whole-fix-3 | 0/8668 | Under the page, whole: a server that accepts and closes is not dialled | app: for the app routes session | the app routes session |
| 996 | under-page-whole-fix-2 | 71/83161 | Under the page, whole: the view's four fixes together (PRs 981, 953, 9 | app: for the app routes session | the app routes session |
| 998 | release-v0 | 70/18172 | quinn-proto: no RTT sample from an ACK held across an outage (held-ack | waiting: inside gather 14 (1044, ready c955fdc5c, RELEASE-GATHER-14-REVIEW); head an ancestor of c955fdc5c | close once 1044 is merged (by hand: 998 alone is into release-v0) |
| 999 | release-v0 | G | Gather 13: what is owed is dialled for until it comes, the cache's cop | waiting: gather 13 itself; ready to merge f85ee6319 (RELEASE-GATHER-13-FIX-REVIEW) | the owner's merge, after 972, 975, 994 |
| 1000 | page-whole-android | 16/3352 | page-whole-phone-cost: the phone kit for route A's cost on Android, an | app: for the app routes session | the app routes session |
| 1001 | app-studies-gather | 13/23908 | App relay, one endpoint: the two page-kept-whole trials joined to the  | app: for the app routes session | the app routes session |
| 1002 | page-whole-phone-kit | 1/3863 | relay-first-picture: where the page's first picture over the app's rel | app: for the app routes session | the app routes session |
| 1003 | app-studies-gather | 13/26117 | loopback-relay: a QUIC miss forgotten once QUIC answers again | app: for the app routes session | the app routes session |
| 1004 | under-page-whole-together | 1/12069 | View while hidden: what the app's view sends and tries once the app le | app: for the app routes session | the app routes session |
| 1005 | app-docs-gather | 0/318 | docs/app: what each app route builds, replaces and keeps in step | app: for the app routes session | the app routes session |
| 1006 | app-docs-gather | 0/17482 | app: React Native as the app around our page (route A), and its trial | app: for the app routes session | the app routes session |
| 1007 | app-docs-gather | 0/267 | Every feature against every way to build the app, by the documents | app: for the app routes session | the app routes session |
| 1008 | app-docs-gather | 0/214 | A complete rewrite with a QUIC library we choose: libraries by toolkit | app: for the app routes session | the app routes session |
| 1009 | app-docs-gather | 0/1166 | FLUTTER-SHELL: our page and our transport inside a Flutter app | app: for the app routes session | the app routes session |
| 1010 | app-docs-gather | 0/302 | Which toolkits run the page's browser code itself, and which only pack | app: for the app routes session | the app routes session |
| 1011 | app-docs-gather | 9/11291 | docs/app: React Native running the page itself, with no web view (read | app: for the app routes session | the app routes session |
| 1012 | page-whole-phone-kit | 0/1544 | page-whole-phone-cost: the kit's app built once by CI (PAGE_APK=) | app: for the app routes session | the app routes session |
| 1013 | app-docs-gather | 0/357 | App evidence: which of the page's asks WebF runs, read in its source | app: for the app routes session | the app routes session |
| 1014 | app-docs-gather | 0/1243 | CHOSEN-QUIC-WEBTRANSPORT-TRIAL: web-transport-ffi on the emulator and  | app: for the app routes session | the app routes session |
| 1015 | safari-bitmap-handoff | 0/12812 | Safari's hold without our code: the smallest page and three.js's examp | waiting: Safari hold "not ours", fix done; stacked on 796 | its fix review; with 796 (D2) |
| 1016 | app-docs-gather | 0/406 | docs/app: how a phone app is stacked, and where the viewer sits in eac | app: for the app routes session | the app routes session |
| 1017 | relay-first-picture | 3/10287 | loopback-relay: forward each frame's reads as they land | app: for the app routes session | the app routes session |
| 1018 | app-docs-gather | 0/84774 | CHOSEN-QUIC-RAW-TRIAL: each phone's own QUIC on wt-pacs/1 (Network.fra | app: for the app routes session | the app routes session |
| 1019 | release-gather-13 | 0/342 | transport: keeping the deep queue short under cubic-restart (theory) | waiting: theory page `cubic-on-a-deep-queue.md`, into gather 13; ready a5ae4a590 (CUBIC-ON-A-DEEP-QUEUE-FIX-REVIEW); 1045 stacks on it | a gather row (the coordinator; none names it yet) |
| 1020 | release-gather-13 | 29/104 | DEFECT-HUNT-PAGE-2: six page defects as failing tests | waiting: inside gather 14 (1044, ready c955fdc5c, RELEASE-GATHER-14-REVIEW); head an ancestor of c955fdc5c | close once 1044 is merged (by hand: 998 alone is into release-v0) |
| 1021 | release-v0 | 1170/1248 | Deploy candidate: gather 13 with cubic-restart the default (DEPLOY-CAN | waiting: the deploy candidate `release-next` 1a5f52324 + wording; ready to deploy (DEPLOY-CANDIDATE-REVIEW); holds 959 | DEPLOY-READY, then the owner |
| 1022 | app-docs-gather | 0/2290 | shell-capacitor: our page and our relay inside a Capacitor app | app: for the app routes session | the app routes session |
| 1023 | safari-bitmap-handoff | 0/307 | Safari's hold: the public record and the documented ways to show a wor | waiting: Safari documented ways: one blocker left (SAFARI-PAINT-DOCUMENTED-WAYS-FIX-REVIEW); stacked on 796 | SAFARI-PAINT-DOCUMENTED-WAYS-FIX-2 (running) and its review |
| 1024 | app-docs-gather | 0/455 | The iPhone's paint condition, from WebKit's sources and PR 796's page  | app: for the app routes session | the app routes session |
| 1025 | release-gather-13 | 32/187 | Second defect hunt, server and ingest: failing tests only | waiting: inside gather 14 (1044, ready c955fdc5c, RELEASE-GATHER-14-REVIEW); head an ancestor of c955fdc5c | close once 1044 is merged (by hand: 998 alone is into release-v0) |
| 1026 | release-gather-13 | 139/427 | Exact band: asks' writes beside an exact file bounded, apart from fill | waiting: inside gather 14 (1044, ready c955fdc5c, RELEASE-GATHER-14-REVIEW); head an ancestor of c955fdc5c | close once 1044 is merged (by hand: 998 alone is into release-v0) |
| 1027 | list-bounded | 40/2208 | list-small-jump: the small-frame jump's cause under the list, and the  | study, kept on its branch: the list studies (list-bounded stack); reviewed | with the list: DEPLOY-WITH-LIST |
| 1028 | release-next | 31/283 | By hand: the page proved on more kinds of host for 1a5f52324, step 1 r | waiting: into `release-next`: BY-HAND.md fixes; no review row | a review row; with 1021 |
| 1029 | release-gather-13 | 81/369 | Admission: only established places make one address's bound apply | waiting: inside gather 14 (1044, ready c955fdc5c, RELEASE-GATHER-14-REVIEW); head an ancestor of c955fdc5c | close once 1044 is merged (by hand: 998 alone is into release-v0) |
| 1030 | release-gather-13 | 72/228 | Receiver and visit count: the second defect hunt's ingest fixes | waiting: inside gather 14 (1044, ready c955fdc5c, RELEASE-GATHER-14-REVIEW); head an ancestor of c955fdc5c | close once 1044 is merged (by hand: 998 alone is into release-v0) |
| 1031 | list-bounded | 49/2488 | list: a message ends the bound's wait; where a jump's begin waits | study, kept on its branch: the list studies (list-bounded stack); reviewed | with the list: DEPLOY-WITH-LIST |
| 1032 | release-gather-13 | 54/159 | downloader: a failed or crashed exact decode is answered | waiting: inside gather 14 (1044, ready c955fdc5c, RELEASE-GATHER-14-REVIEW); head an ancestor of c955fdc5c | close once 1044 is merged (by hand: 998 alone is into release-v0) |
| 1033 | release-v0 | 1170/2185 | deploy-browsers: the candidate and the deployed commit in a reader's b | lab only, kept: deploy-browsers: no new fault; no review row | none; close when DEPLOY-READY has read it |
| 1034 | release-gather-13 | 43/150 | downloader: no session but the one in use left open at a network chang | waiting: inside gather 14 (1044, ready c955fdc5c, RELEASE-GATHER-14-REVIEW); head an ancestor of c955fdc5c | close once 1044 is merged (by hand: 998 alone is into release-v0) |
| 1035 | release-gather-13 | 31/118 | client: a restored context clears a paint's loss and names its rendere | waiting: inside gather 14 (1044, ready c955fdc5c, RELEASE-GATHER-14-REVIEW); head an ancestor of c955fdc5c | close once 1044 is merged (by hand: 998 alone is into release-v0) |
| 1036 | release-gather-13 | 31/140 | viewer: a report names no renderer kind until the painter names one | waiting: inside gather 14 (1044, ready c955fdc5c, RELEASE-GATHER-14-REVIEW); head an ancestor of c955fdc5c | close once 1044 is merged (by hand: 998 alone is into release-v0) |
| 1037 | release-gather-13 | 75/211 | downloader: the exact decoder's deadline armed, a never-up exact decod | waiting: inside gather 14 (1044, ready c955fdc5c, RELEASE-GATHER-14-REVIEW); head an ancestor of c955fdc5c | close once 1044 is merged (by hand: 998 alone is into release-v0) |
| 1038 | list-bounded | 57/2333 | list-opening-redials: the opening's second dial is the 200 ranked unde | study, kept on its branch: the list studies (list-bounded stack); reviewed | with the list: DEPLOY-WITH-LIST |
| 1039 | release-next | 340/1244 | The list in the product, off: the page's want as one list where the se | waiting: the list in the product, off; fix done, its review queued | LIST-IN-THE-PRODUCT-BRANCH-FIX-REVIEW, DEPLOY-WITH-LIST |
| 1040 | valdi-our-view | 67/12828 | Valdi trial: our painter in a Valdi screen, behaviour on an emulator a | app: for the app routes session | the app routes session |
| 1041 | list-in-the-product | 12/875 | Lab: the list under cubic-restart — set 1, the trial stopped at the r1 | waiting: lab: the list under cubic-restart; fix ready 25ae007c3, set 2 on the fixed tip landing | LIST-UNDER-CUBIC-ON-FIXED-TIP and its review |
| 1042 | release-v0 | 28/100 | client/native: a redialled session asks only what is owed | waiting: native client: a redialled session asks only what is owed; review queued | NATIVE-REDIAL-ASKS-OWED-FIX-REVIEW |
| 1043 | release-gather-13 | 53/182 | downloader: a switch during a resume's own dial dials the new network  | waiting: a switch during a resume dial, into gather 13; ready e1729cad9 (CHANGE-DURING-RESUME-DIAL-REVIEW); 1048 stacks on it | with 1048, then a gather row (the coordinator; none names it yet) |
| 1044 | release-v0 | 1694/20420 | Gather 14: the two hunts' reviewed fixes and the held ACK's RTT, on ga | waiting: gather 14 itself, on gather 13; ready c955fdc5c (RELEASE-GATHER-14-REVIEW) | the owner's merge, after 999 |
| 1045 | release-gather-13 | 26/1517 | transport: the capped cubic-restart's relay trial, pre-registered (pro | waiting: the capped cubic-restart trial, protocol pushed; stacked on 1019 | CUBIC-QUEUE-CAP-BUILD (running), then its run |
| 1046 | release-v0 | 989/1063 | Test gaps since 12-22: seven tests | waiting: seven tests (TEST-GAPS-2); review running | TEST-GAPS-2-REVIEW |
| 1047 | release-v0 | 830/1867 | docs: the reviewed study pages the release cites (524, 794, 876); twel | waiting: three study pages (524, 794, 876), twelve left out; ready e1958e29d (STUDY-PAGES-GATHER-REVIEW) | the owner's merge, after 999 |
| 1048 | release-gather-13 | 70/240 | downloader: an overtaken dial changes nothing the current one reads | waiting: an overtaken dial changes nothing (F1 of CHANGE-DURING-RESUME-DIAL-REVIEW); review queued | OVERTAKEN-DIAL-NO-EFFECTS-REVIEW |
