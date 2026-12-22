# GATHER-FIXES: the list (2026-12-22 22:40 UTC)

**Cut: 2026-12-22 23:50 UTC** (GATHER-FIXES-FIX). Every PR of `docs/queue-measure-2026-12-22.md` whose last review ended
"ready to merge" by the cut, in `docs/queue/DONE.log`'s time, and that `claude/release-v0` (`524e57ed0`) does not already
hold. Read from each review's status file on `claude/work-ledger`. In merge order; the rows below the first table's
last are GATHER-FIXES-FIX's, on `0131c725e`.

## In: merged `--no-ff` at the reviewed commit

| PR | branch, commit | what it changes | why in |
| --- | --- | --- | --- |
| 644 | image-push-retry `2e57ee97a` | server images: the registry push is retried after a pause | CI fix; first by the brief |
| 622, 650 | websocket-fallback `79b19c1a4`, websocket-fallback-build `52cdc7db3` | reader: when WebTransport cannot open or goes silent, the viewer goes on over WebSocket | built and adopted (client design §Decided); 650 holds 622 |
| 629 | goodbye-ends-fill `8e83df669` | server: a reader leaving mid-load stops the sending at once | defect fix, no owner decision (its review) |
| — , 652 | waste-decode `c1991bcc0`, fill-stops-short `819aec0d5` | reader: after a jump to the end and back, loading no longer stops a few slices short | adopted (cache plan §11.16); 652 holds the study |
| 645 | paint-reuse `a32dd6c38` | reader: a switch keeps the paint's textures while size and format hold | decided in client design, 12-22 |
| 643 | av1-unused-out `db1f0cf5e` | code: two AV1 shapes nothing serves taken out, refused by name | adopted removal |
| 639 | unused-code-out `4d87ce1ff` | code: unused upload, cancel and setting paths taken out | adopted removal |
| 636 | minor-defects-fix `f9d6e6557` | server and reader: five small defects fixed | fixes |
| 659 | replaced-decoder-group `c683e86e6` | reader: a group whose decoder is lost mid-way is decoded again from its keyframe | adopted (client design) |
| 649 | dav1d-on-need `6deb56d4f` | reader: the fallback AV1 decoder is fetched only when needed (first picture ≈0.25 s sooner) | met its three registered rules |
| 634, 662 | list-connect-worker `ca89b2c07`, exact-connect-worker `0fec116e6` | reader: a failed connection no longer leaves a download worker running | fixes; 662 sits on 634 |
| 660 | mended-frame-test `2f5319713` | code: a test that catches a mended frame labelled exact | test only |
| 640 | want-order-once `ace786db8` | reader: what to fetch is worked out once per move, not per frame | adopted |
| 642, 666, 670 | kept-pass-on-need `170fe89bb`, keep-set-beside-order `d7fcae08b`, keep-set-beside-order-fix `3a2d7d7e5` | reader: the stored-frame passes run only on need and no further than the decoders take | adopted §11.17, §11.18; §11.19 not adopted and reverted in 670; 670 holds 666 and 642 |
| 638 | cache-write-no-copy `1d66170e1` | reader: no throwaway copy of each frame when caching (158 MB less a first visit, ≈12 % more downloader CPU) | adopted by its registered rule; **the owner may still revert** (its page) |
| 641 | websocket-close-lag `3bc8ca7a9` | server: over WebSocket a reader's goodbye is heard at once | adopted |
| 647 | web-image-slim `c8622f8a6` | server image: the web container on slim nginx, ≈20 MB smaller | adopted; **without `.github/workflows/web-base-check.yml`** (its review, m1) |
| 665 | isolation-need `77c8ed5b8` | code: the viewer no longer refuses to start without the isolation headers; the headers stay deployed | the headers' default is unchanged |
| 635 | findings-docs-fix `f9844830f` | docs: four outdated lines corrected | docs fix |
| 637 | lab-out-of-product `fa51d36bc` | code: lab-only code taken out of the product | its fix's review done 12-22 (added after this list's first push) |
| 668 | stall-from-oldest-ask `cbf18c58d` | reader: a dead path is found ≈3 s after it goes silent at a reading pace, not 6.4 s | (a) and (b) kept by its registered rule |
| 668 | stall-from-oldest-ask `944864579` (on `cbf18c58d`) | docs: the stall page's dark starts read as unfinished at the timeout, not hung | its last review (STALL-PAGE-HANG-FIX-2-REVIEW, 23:28) passed `944864579` |
| 673 | quic-patch-out `fd0798a64` | server: the private patch to the QUIC library taken out, connections set up as before | ready (QUIC-PATCH-OUT-REVIEW, 23:04), with its m1's two lines in `docs/paths-inventory.md` B5, B6 |
| 672 | one-downloader `e5015c2c8` | docs: one downloader or two, a page; nothing built | ready (ONE-DOWNLOADER-FIX-REVIEW, 23:12) |
| 681 | start-under-blackout `b8436ca0f` | reader: a first dial a blackout ends at the start is tried again, as a re-dial is | ready (START-UNDER-BLACKOUT-REVIEW, 23:21); its m1 test is a row of its own |
| 663 | return-seen-wait `d9a2d3697` | reader: a return to frames already seen does not share the decoders with frames it has left (≈60–75 ms sooner on the rig) | ready (RETURN-SEEN-WAIT-FIX-2-REVIEW, 22:42); was Out as not ready |
| 675 | av1-lossless-to-lab `bb2922223` | code: lossless AV1 decoded in the lab only; the product refuses it by name | ready (AV1-LOSSLESS-TO-LAB-REVIEW, 22:47); its m1 test is AV1-LOSSLESS-TO-LAB-FIX |

## Studies: documents (with their lab tools and rows, no product code)

Merged at the reviewed commit, the branch touching only `docs/`, `lab/` and its own one-branch workflow:
615 native-switch-harness `8cf66ed85`; 631 waste-transport `c3fc22ac5`; 651 window-follows-cwnd `ef631c40a` then 655
window-held-cause `4b82eb978`; waste-disk `b11678b9c`; 656 keep-ahead-depth `eb3780dff`; 661 jump-slow-mode `9e9b5ee4e`;
626 emulator-data-off `f16f7a738` then 628 http3-switch-emulated `77730d9ae` (adds the `lab/http3-get` workspace
member); 625 fast-link-design `568ff31cb`; 653 phone-controller-cell `cd5b6c9e8`; 630 native-parts-survey `0e2e88df9`.

Taken as files, not merged, because the branch also carries code that is not to ship: 603 htj2k-transports
`3f1c108eb` (the server's `lab-get` feature); 633 sent-bytes `ff95d10b7` (holds 603); 657 decoder-repin `585c0c96b`
(the rebuilt decoders it did not adopt).

## Out

| PR | branch, commit | why |
| --- | --- | --- |
| 632, 654, 664 | jump-wait `d5f18195a`, jump-wait-scroll-cost `c795c2248`, stop-keep-reach `f22af802d` | which stop on a jump: the owner's choice (brief's Out list) |
| 658, 667 | sent-bytes-fix `56e6a4ddd`, fill-written-once `a86e91d9b` | both hold jump-wait's stop (`d5f18195a` is in each); `bbr-delivered` would have come opt-in with 658 |
| 646 | idle-decoders `ff0a8361f` | its page did not adopt it: both settings off, `idleDecoderMs` the owner's |
| 648 | disk-readers `461b927e0` | a plan whose runs need server lab levers; nothing measured, nothing to keep yet |
| 669 | openjph-c-abi `22618409e` | the C ABI decoder (the brief's Out list), though OPENJPH-C-ABI-FIX-REVIEW (22:43) ended ready |
| 682 | deploy-exact-websocket `8eeea3e50` | ready (DEPLOY-EXACT-WEBSOCKET-REVIEW, 23:32), but its fix row DEPLOY-EXACT-WEBSOCKET-FIX (m1, m3) was appended 23:50 and is not done: in once its review passes |

Result: `claude/release-gather-fixes` `0131c725e`, draft PR 679 into `claude/release-v0`, CI gate green (run 51190757007). Gather commits beyond the
merges: 629's test given a `Planner` (637's `drive`); the image copies `lab/http3-get` (628); line docs trimmed; rows naming a runner path left at their commits.

GATHER-FIXES-FIX (2026-12-22): merged on `0131c725e` in the order above, each `--no-ff` at the commit named; conflicts
named in each merge's message. Composed beyond the conflicts: 649's `init` probes each of the series' layouts through
675's one-layout `webcodecs()`; 663's `waitsForWant` reads 640's `decodeAt` (663 was built on `decodeOrder`, which 640
replaced). Reviews ended by the cut and not ready, so not listed: GATE-LAB-ASIDE-REVIEW (676), ONE-DOWNLOADER-REVIEW
(672's earlier commit), SURFACE-CENSUS-REVIEW (677), STALL-PAGE-HANG-FIX-REVIEW (668's `cbf18c58d`),
PAGE-MESSAGES-TRIM-REVIEW (684). The C ABI decoder's review closed no owner choice: still Out.
