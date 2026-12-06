# Client

Last verified 2026-12-04 (each round load's code recorded and read), 2026-12-03 (round 2's memory read, ROUND2-MEMORY-READ; round 2's first picture timed as round 1's, ROUND2-HARNESS-FIX; round 3's rest planned, DEVICE-ROUND-3-PLAN), 2026-11-25 (the whole groups' window timed again, a non-regressor, WINDOW-WHOLE-GROUPS-MEASURE-3; re-reviewed, WINDOW-WHOLE-GROUPS-FIX-2-REVIEW; by the direction of travel, WINDOW-WHOLE-GROUPS-FIX-2; timed, WINDOW-WHOLE-GROUPS-MEASURE-2; kept on a rock, WINDOW-WHOLE-GROUPS-FIX), 2026-11-24 (whole groups in the view's memory window; the dial before the pair; the exact frame without a request, sized; the next AV1 unit sent while the last is read back, DECODE-OVERLAP), 2026-11-23 (the engines' path fix; the memory a navigation leaves; the view's default memory bound, its second fix and its re-review; stale client code), 2026-11-22 (the README's *Frames*; the asking model, its fix and re-review; series that are not stacks, theory only, its review, fix and re-review), 2026-11-21 (the OpenJPH bump, #425; the engine review, its fix and the re-review), 2026-11-20 (the engine smoke), 2026-11-19 (the engine matrix), 2026-11-18 (the reports' verdict review), 2026-11-15 (the reports' protocol) and 2026-11-14 against `claude/unified-client` `e5b20cba` and
`claude/direction`'s line doc of 2026-11-12; the owner's decisions of 2026-11-14 to 16 folded 2026-11-17 from
`claude/work-ledger:docs/queue-client-2026-11-14.md`.
The product: [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §The product. The design, its rules, decisions and open
questions: [`../client/design.md`](../client/design.md); the findings: [`../client/evidence/`](../client/evidence/).

## Goal

The browser client a 2D viewer will sit on: fast fills and low on-demand latency on a phone over lossy wireless, every
exact frame bit for bit, and only checked claims on screen.

## In flight

* **The next AV1 unit while the last is read back** (DECODE-OVERLAP, 2026-11-24, `claude/decode-overlap`, PR 447, a draft
  into `claude/unified`): the read-back is 39–46 % of a WebCodecs frame on `dbts_b1-q8-g8` in the cloud, measured; the
  overlap built, tests mutated; on the 4-core host the bench's span is +3.5 % at 1× and −21.5 % at a 4× throttle
  that idles the thread, not a result ([`../decode/README.md`](../decode/README.md) §The read-back's share).
  DECODE-OVERLAP-MEASURE owes the view's fill, interleaved against the tip.
* **The exact frame without a request** (EXACT-UNASKED, 2026-11-24, `claude/exact-unasked`, a draft into
  `claude/unified`, docs only): a dwell trigger sized from the delivery run's C1 rows
  ([`../client/evidence/exact-unasked.md`](../client/evidence/exact-unasked.md)): one frame a dwell, 0.2–1.3 s after
  the trigger on short round trips for every phone class, 6.2–7.2 s on a loaded one; recommended yes for the owner
  (it extends the decided "on an explicit Lossless request" by one case). Reviewed 2026-11-24
  (EXACT-UNASKED-REVIEW, PR 440's body): blocker B1, *T*d misreads Beard 1994 (0.2 s is a display time, 0.54 s the
  per-step pace), and m1–m6. Fixed 2026-11-24 (EXACT-UNASKED-FIX): *T*d argued above the step pace (1.0 and 2.0 s
  sized, **theory**, no source), §3.2 recomputed (CR 2.4–3.1× over ACR's 3 s; LOSS at 2.0 s partly over), §3.4's
  shares said to hold only above the step pace, m1–m6 and n1–n2 fixed. Re-reviewed 2026-11-24
  (EXACT-UNASKED-FIX-REVIEW, PR 440's §Re-review): no blocker open, the loop closed; minor r-m1 (the owner's line to
  carry *T*d > 0.54 s) and r-m2 (§6's neighbour decoded at the class's speed: CLEAN up to 0.78 s, not 0.68).
* **Whole groups in the memory window** (WINDOW-WHOLE-GROUPS, 2026-11-24, `claude/window-whole-groups`, a draft into
  `claude/unified`; IMPROVE-1's first candidate): a series in groups is held, wanted and let go a whole group at a time,
  at least two; one pass over 50 frames of G = 8 under W = 15 put 268 frames on the wire forward and 280 back before
  it, 34 and 40 after (`client/view/window.test.mjs`, a stand-in transport; frames, not time)
  ([`../client/evidence/what-a-view-asks-for.md`](../client/evidence/what-a-view-asks-for.md) *M, the budget*). Measured 2026-11-25 (WINDOW-WHOLE-GROUPS-MEASURE): one
  blocker, the want's neighbour group flipped on a one-frame step (rocking 19|20 at W = 15: 48 frames); fixed 2026-11-25
  (WINDOW-WHOLE-GROUPS-FIX): a group the last want named ranks one frame nearer, so no adjacent pair rocked refetches
  (W = 15, 24, 54, G = 8; a stand-in transport). Timed 2026-11-25 (WINDOW-WHOLE-GROUPS-MEASURE-2, `dbts_b1-q8-g8`, a
  relay's CLEAN and LTE forms, 1× and 4×, *measured*): a pass's bytes ÷ 1.3 to ÷ 3.3 against the tip (predicted ÷ 4 to
  ÷ 8, a miss), forward waits gone on CLEAN and LTE 4×; one blocker: a backward step into each group's last frame waits
  for the group, 3 to 7 times the tip's on CLEAN, so not yet a non-regressor. Fixed 2026-11-25
  (WINDOW-WHOLE-GROUPS-FIX-2): once two steps agree, the neighbour the reader moves toward ranks a group nearer, so a
  backward pass wants the group behind 7 steps before its last frame, not 3 (`window.test.mjs`, W = 15, G = 8); a reader
  turning back in a group's first three frames pays for it (*derived*, not timed). Re-reviewed 2026-11-25, no blocker open.
  Timed again 2026-11-25 (WINDOW-WHOLE-GROUPS-MEASURE-3, the same cells against `8459a0a7b`, *measured*): no step waits
  either way on CLEAN at 1× and 4× or on LTE 4×; on LTE 1× the waited sums ÷ 10 forward and ÷ 2.4 backward of the tip's,
  four backward waits left (not diagnosed); bytes ÷ 1.4 to ÷ 3.2: a non-regressor. The record:
  `claude/work-ledger:docs/queue/WINDOW-WHOLE-GROUPS-MEASURE/findings.md` §Timed cells, §FIX-2, §Re-review 2 and §Timed cells again.
* **The view's memory bound** (VIEW-MEMORY-BOUND, 2026-11-23, `claude/view-memory-bound`, a draft into
  `claude/unified`): the view holds 256 MiB of decoded frames a tab by default, in the series' frames, farthest first
  ([`../client/evidence/what-a-view-asks-for.md`](../client/evidence/what-a-view-asks-for.md) *M, the budget*); the
  size per device class is phase 2's; on V8 the bound is on what the store keeps, not on resident memory (not measured).
  Reviewed 2026-11-23 (PR 435 §VIEW-MEMORY-BOUND-REVIEW): one blocker, the want not cut to the window, so a series
  over the budget is fetched whole and, under the worker view, re-asked outside the window on each step. Fixed 2026-11-23 (VIEW-MEMORY-BOUND-FIX): with no cache the want and the
  page view's fill stop at the window, a test per view; `W_min` not built, said; re-reviewed 2026-11-23 (PR 435
  §Re-review): round one closed, one new blocker: the page view's window never follows the reader, so past the first
  window each step waits for its frame (unit probe). Fixed 2026-11-23 (VIEW-MEMORY-BOUND-FIX-2): past the window with
  no cache the page view's store asks each step's misses as the worker view's does, and the fill's progress counts the
  window's frames held; a test each, mutated. Re-reviewed 2026-11-23 (PR 435 §Re-review 2): every
  finding closed or argued, no blocker open; three minors (a progress test with a cache, `viewer.js` untested, a step
  during the page view's fill now ends the fill's run as the worker view's does).
* **The dial before the pair** (DIAL-BEFORE-PAIR, 2026-11-24, `claude/dial-before-pair`, PR 448, a draft into
  `claude/unified`; IMPROVE-1's candidate 3, `claude/work-ledger:docs/queue/IMPROVE-1/candidates.md` §4): the session
  dials while an optimal-quality series' pair is fetched and checked, and the decoder manifest is fetched beside the
  metadata; no frame is painted or labelled before the check passes, in either view, and a refused pair closes the
  session and paints nothing ([`../../client/README.md`](../../client/README.md) §Optimal quality, exact on request).
  Tested by `client/view/controller.test.mjs` and `client/viewer/demo-check.mjs`'s held-pair passes, mutated; its
  effect on the first picture (predicted −1 to −2 round trips, nothing at 10 ms) is DIAL-BEFORE-PAIR-MEASURE's, not
  measured here. *Measured 2026-11-25* (DIAL-BEFORE-PAIR-MEASURE, `dbts_b1-q8-g8` cold through a relay, both views,
  7 interleaved rounds with the A/A pair): −2.0 to −2.3 round trips at 100 and 400 ms, nothing at 10 ms; the manifest
  still precedes the dial, fetched with the pair rather than beside the metadata (PR 448's §DIAL-BEFORE-PAIR-MEASURE m1).
* **The unified branch** `claude/unified-client` (the client, optimal-quality and native lines): the demo tip with the
  cleaning and the renames merged; one `info.path` left in `lab/faultbench/index.html` (now `info.route`), a finding in
  #382. Reaches `main` through #367 then #250, on the owner's word ([`release.md`](release.md)).
* **The documentation round** of 2026-11-14 on `claude/docs-client` (#384, a draft into `claude/unified-client`): one home
  for the client's design, evidence and work state, done for round 1 on 2026-11-15: structure, fold, page
  ([`../client/design.html`](../client/design.html)), review and its fixes (#384 §Review, §Fix). Merging it is the
  owner's word; waiting for the owner, the six contradictions in [`../client/design.md`](../client/design.md) §Open.
  **The next round folds**, in the same structure, one `docs/<subject>/` each: codecs (`docs/av1/`, `docs/lines/codecs.md`
  and its σ, decode-ratio and Q items the fold left), transport (`docs/transport/`, `docs/WIRE.md`, the link-conditions
  line), the server and disk (`docs/adr/disk-access.md`, the read path), metadata; and the other client ADRs
  (`docs/adr/exactness-in-production.md`, `claude/telemetry-client:docs/adr/telemetry-in-production.md`) into
  `docs/client/evidence/`. Also left by this round: `docs/decode/README.md`'s per-engine statements (its lines
  1828–1861, 2016, 2886) found by two writers; the glossary's *display level*, *reconstruction digest*, *transport
  file*; `client/README.md`'s results not yet moved to evidence; the in-file arm labels (M1–M5, S1–S3) kept by the review.
* **The cache survey**, theory only, 2026-11-14
  ([`../client/evidence/cache-options.md`](../client/evidence/cache-options.md)): leaning OPFS as built; owed, a
  phone's cold read and check and sustained write of a 17 MB frame (its §5). The plan to choose the store empirically,
  by the method now in `CLAUDE.md` §Measurement: #385.
* **Hardware decode, re-read from sources** 2026-11-14 (HW-DECODE-DEEP, `claude/hw-decode`, a draft into
  `claude/docs-client`): no browser hardware path serves the optimal-quality view with its checks; the Galaxy S23's
  SoC brief lists no AV1 decoder (a republished Qualcomm release says it has one); a device probe for the next phone
  round ([`../decode/hardware.md`](../decode/hardware.md) §11–§17). Reviewed 2026-11-14 (HW-DECODE-DEEP-REVIEW, §18):
  15 of 15 sampled sources hold; only desktop Chromium's 8-bit GREY420 returns samples for the check; no spec defines
  the YUV-to-RGB conversion a GPU hash would need; `prefer-software` has no recorded reason, a line owed beside it.
* **The cache plan**, 2026-11-14 ([`../client/evidence/cache-plan.md`](../client/evidence/cache-plan.md)): four
  survivors of a sourced screen (OPFS sync, OPFS async, IndexedDB, Cache Storage), each given its best design and an
  advocate before a pre-registered run; the rows in `claude/work-ledger:docs/queue-client-2026-11-14.md`. Its §7, the four designs, written 2026-11-14 before any build: one store worker each, the decoders posting
  slot numbers; OPFS sync writes from the slot with no copy in script; IndexedDB and Cache Storage keep a Firefox private
  window's data where OPFS is off, and cannot say whether a series fits before writing it. Next, an advocate per design. OPFS sync's advocate (2026-11-14): reads before
  write pieces, `truncate` at open, and a second tab that reads, proposed for all four. OPFS async's advocate, 2026-11-14 (§7.2): a file per group of frames up to 8 MiB (a ~17 ms cost a file on Firefox makes a file a frame miss the fill at 512²), a buffer a write in flight, Chromium's quota refusal before close traced; eight disadvantages left, two shared-rule proposals. IndexedDB's advocate (2026-11-14): the value a
  `Blob` (no Snappy pass, no 17 MB SQLite row), one write transaction in flight with reads first, `estimate()` at open.
  Cache Storage's advocate (2026-11-14): a reused or streamed body, `estimate()` at open, Gecko's Snappy and CRC32C and
  WebKit's SHA-1 on every frame both ways; a slot freed once a writer holds its copy, proposed for all four. The protocol, pre-registered 2026-11-15 (§8): the shared proposals that enter (a second tab reads, a slot freed once copied, a miss served from what the writer holds, a bounded wait after eviction), eleven cells with bars and predictions, OPFS-SYNC′ the A/A arm, a floor probe beside every run, six mutants; WebKitGTK installable on the host, not yet run. Next, CACHE-BUILD-HARNESS. The run, 2026-11-18/19 (§9, *measured*, one 4-vCPU container, feeders not decoders): no arm passes on Chromium 153 or Firefox 159, every arm failing L's PSS bar at 512² on both; OPFS-SYNC and OPFS-ASYNC pass R, W and O where IDB and Cache Storage miss R and O on Firefox; Chromium's OPFS-SYNC second tab ended with 3 frames not exact over 4 rounds, unreported by its re-check; WebKitGTK 2.52.6 not run (no `SharedArrayBuffer`, no OPFS). The verdict review, 2026-11-19 (§10): §9 recomputes cell for cell (one correction: Firefox saturated at S2 and S3 4×); no passer on either engine, by rule 3. IDB's and Cache Storage's read losses are their APIs' (the floor at or over the bar); the PSS failures at 512² sit within the A/A pair's own PSS spread; Chromium IDB's ~1.2 GiB is theory, a `Blob` held per frame; T's three are failed re-reads or mismatches, which the rows cannot separate, not shown to be wrong frames painted. Owed: §10.4's run (PSS by process, IDB `value=buffer` on Chromium, T's record, OPFS-ASYNC one handle a group). The cache stays off.
* **Which results hold in which engine** (ENGINE-MATRIX, 2026-11-19, sources only:
  [`../decode/engines.md`](../decode/engines.md)): every row measured or cloud-runnable in Chromium, all but the
  reports in Firefox (its WebCodecs route fails by design, dav1d serves), none measured in Safari, where the view's
  WebCodecs route needs AV1 hardware, WebTransport macOS or iOS 26, and shared memory the embedder's choice.
  ENGINE-SMOKE, 2026-11-20 (§Measured, *measured*, one container, Firefox 160.0.1 and 159.0.1): the demo pair holds in
  Firefox through dav1d, both views; the dispatch rig fails 17 of 781 there, its 8-bit G = 8 groups inexact once
  Firefox's `VideoDecoder` takes them (cause not traced); cell 2's command cannot serve a pair (run instead through
  `demo-pair.sh`); every Chromium offers draft-02 alone; `getStats()` from Chromium 160. ENGINE-REVIEW, 2026-11-21
  (findings in PR 410's body): E1–E26 hold verbatim at their pins; the raw rows carry §Measured; the G = 8 failure is
  the WebCodecs route's alone (the rig's dav1d variant of the same clauses passes on 159 and 160); one blocker, the
  matrix's rows 1, 6, 7, 11 and 12 left uncorrected where §Measured contradicts them. ENGINE-REVIEW-FIX, 2026-11-21:
  those cells and the "So" corrected in place, dated, old text quoted; m1–m4 with them (BCD's Firefox `getStats` note
  quoted and shown stale; 160.0.8173.0 named pre-release; WebKit WebTransport runtime-gated on 26, unconditional
  from 27; `createWritable`'s two settings). ENGINE-REVIEW-FIX-REVIEW, 2026-11-21 (PR 410's body §Re-review): B1 closed, every
  corrected cell matches the raw rows, the four sources re-fetched verbatim, nothing else changed; three nits, one
  outside the fix (Chromium's cell-6 file holds two interleaved D1 runs, two loads of one failing to open). ENGINES-PATH-FIX, 2026-11-23: `engines-smoke/c7-webkitgtk-cache-probe.log` lines 2
  and 3 redacted, a container path made relative to the repository, for `scripts/check_personal_paths.sh`. Next, ENGINES-PAGE.
* **`client/README.md` *Frames*, corrected 2026-11-22** (CLIENT-README-CACHE-FIX): no frame leaves memory, writer
  or not; `FrameStore`'s `budget` is in frames and no caller passes one. The 256 MiB window stays a proposal
  ([`../client/evidence/cache-in-opfs.md`](../client/evidence/cache-in-opfs.md)); the cache stays off.
* **Two failures from the phone run**, each owed theory, a simulated reproduction, a failing test and its fix as a
  draft PR, then a review: a failed Lossless not retried after a lossy fill; a hidden page losing its AV1 decoder
  mid-group.
* **The memory a navigation leaves** (MEMORY-LEAK-TRACE, 2026-11-23,
  [`../client/evidence/navigation-memory.md`](../client/evidence/navigation-memory.md); findings, no fix): the page view's
  frames are `SharedArrayBuffer`s held on the page's thread, which V8 does not count toward collection, so after a
  navigation they stay resident: one renderer 1.6 → 4.1 GiB over four `dbts_b1` loads in headless Chromium 153, the
  view worker flat in the cloud; not the back/forward cache. The cause is established for the cloud page view only:
  on the phone the loads after its two worker-view loads grew +1 452 and +1 528 MiB, where the same order in the
  cloud (`dbts_b1-q8-g8`) adds +7 and −43, so the phone's growth there is unexplained (the URL's view not proof of
  what ran, hardware decode; PHONE-READ-CODE-CHECK open). The releases in reach are the view worker (VIEW-PAGE's
  call) or transferred buffers on the page view (a copy each paint, and an unrun experiment's to adopt).
  Reviewed 2026-11-23 (PR 434 §MEMORY-LEAK-TRACE-REVIEW, one blocker); fixed the same day (MEMORY-LEAK-TRACE-FIX); re-reviewed (§Re-review): B1 open only in the
  row's status Result, so round two (MEMORY-LEAK-TRACE-FIX-2): that Result corrected in place, and the cloud rig's URL
  (no `overlay=1`, no `beacon=`) and unrecorded series stated in the evidence. Re-reviewed again the same day (§Re-review 2): no blocker open.
* **D0's hardware-decode probe** on `claude/hw-probe` (`lab/devices/`, row HW-PROBE-PAGE): built, headless test
  green in Chromium 153 on software paths only (2026-11-14); draft PR #393, reviewed 2026-11-15 (its body §Review):
  every RGB copy and WebGL2 read there fits studio-range expansion even where the frame says `fullRange: true`, so
  the probe's RGB and paint "exact" counts measure the range, not precision. The phone run stays with `phone-tests`.
* **The owner's decisions of 2026-11-14 to 16** (amendments 16–23 of the client queue): in
  [`../client/design.md`](../client/design.md) §Decided, one row each, and the HTJ2K-only path with a reduced first
  picture and the 220-level checked hardware view in §Open; the rows that carry them, PRs 378, 389, 392, 394–397, 400.
* **Series that are not stacks**, theory and sources only, 2026-11-22
  ([`../client/evidence/non-cine-series.md`](../client/evidence/non-cine-series.md), row NON-CINE-OPTIONS): large
  single frames (half the pictures of a DBT exam) keep the exact frame alone, with an exact level picture first as
  the one arm worth a cloud run (its §7, predictions written); ultrasound stills are a stack of exact frames, held
  back by three ingest refusals; over 12 bits waits. Read, not run: the painter makes no test against
  `MAX_TEXTURE_SIZE`. The owner's five calls are its §8.
  *Reviewed 2026-11-22 (NON-CINE-REVIEW, PR 431):* arithmetic and repository claims hold; one blocker, the level
  picture of a 70 µm frame put at level 1 with a share measured on other series while `ffdm_d`'s measured level-2
  cells (7.0–7.5 %, decode ×0.08, first picture ×0.09–0.27) went unused; eleven minors. *Fixed 2026-11-22
  (NON-CINE-REVIEW-FIX):* level 1 (a phone's device pixels) labelled carried, level 2 measured beside it, §7 cut to
  level 1 and V; the minors in place. *Re-reviewed 2026-11-22 (NON-CINE-REVIEW-FIX-REVIEW):* B1 and m1–m10
  closed, no blocker open; four new minors (n1–n4 in PR 431's body: level 2 is a phone's left–right hanging, not a
  laptop's; every handheld must decode AV1, in software if not hardware). Next: the `non-cine-series` page.
* **The device model**, theory only, 2026-11-20 ([`../decode/mobile/device-model.md`](../decode/mobile/device-model.md)):
  a phone's decode, cache and decoder floors from its fast cores' speed and count, a range per price band, and the
  prediction for the 2026-11-21 round pre-registered (HTJ2K at 14–22 ms effective a `dbts_b1` frame with three
  decoders, half the protocol's carried ratio; arm B wire-bound). Reviewed 2026-11-20 (PR 414 body): two blockers;
  fixed the same day, before the 11-21 12:00 deadline: cell 2 derived (8–10 of 16 below 1, *no difference shown*
  unless the link gives over ~760 Mbit/s), the premium view band 33–48 ms. Re-reviewed 2026-11-20 (PR 414 body §Re-review): no blocker open. Owed: the round's read.
* **The frame's fault model**, theory only, 2026-11-22
  ([`../client/evidence/integrity-model.md`](../client/evidence/integrity-model.md)): the frame check covers the
  store to the decoder and nothing replaces it; uncovered with a green label are a damaged display parameter in the
  metadata, a held frame damaged after its check, a stale texture and frame *j* painted for *i*; a withheld frame
  leaves the previous frame's picture (read in code); three failures share *Lossless check failed*. Reviewed
  2026-11-22 (PR 429 body): one blocker, eleven minors. Fixed 2026-11-22: a refused frame is asked again by the next
  want after every failure, unbounded, on both refs (read in code; the store's half in a scratch run), a finding
  against amendment 22 (§6, fault-bench cell 12). Re-reviewed 2026-11-22 (PR 429 body §Re-review): every finding closed,
  no blocker, two nits; next the `frame-integrity` decision page; six calls
  for the owner in its §9, twelve fault-bench cells in its §8.
* **What a view asks for, a model**, theory only, 2026-11-22 ([`../client/evidence/ask-model.md`](../client/evidence/ask-model.md),
  `claude/ask-model`): one key, a frame's need time, orders the want, the store's letting go and the transport's
  commitment; with no slice skipped each side is asked nearest-first whatever the reader does; `waitAhead` stays
  off for DBT (k is the frames committed, not 8), `span` and `holdEveryOther` have no state to act on. Reviewed
  2026-11-22 (PR 430 body §ASK-MODEL-REVIEW): two blockers, P1's legs fit the window so its arms cannot differ, and
  the window behind a back-and-forth reader not shown under the file's own model. Fixed 2026-11-22 (ASK-MODEL-FIX):
  §5 redone as a simulation of the model (derived; `claude/work-ledger:docs/queue/ASK-MODEL-FIX/legs.py`): under
  no skip a scroll's window at a turn is the leg just crossed whatever the split, so the behind split is struck;
  the hold lets go behind first while the reader moves and stays centred while the reader dwells; P1 now has legs
  longer than the window, P1b a dwell at each turn. Re-reviewed 2026-11-22 (PR 430 body §Re-review): no blocker
  open; four minors for the page (P2's one-way order is a start-up transient, the cine gate needs μ, the closed
  form's gap, item 3's optimum not simulated). Owed: the `asking` page; a protocol row for its §7 only on the
  owner's yes.
* **The load report** (#370, `claude/telemetry-client`): owed a review by a session that did not write it, then its
  cost and delivery runs. The safety report for exactness failures (the 2026-11-14 decision) is not built.
* **The reports' options** (2026-11-14, theory and a plan,
  [`../client/evidence/report-plan.md`](../client/evidence/report-plan.md)): carriers BEACON, KEEPALIVE, SESSION and
  receivers NGINX, RECEIVER survive the screen; PR 370's build is one candidate. Chromium has no WebTransport
  `getStats()`, so the phone's link comes from the server's QUIC record. Owed: the REPORT-* rows of
  `claude/work-ledger:docs/queue-client-2026-11-14.md`.
  BEACON's advocate (§3.1, 2026-11-14): the hybrid with a delta per hide as its design, the hide-once build its A arm
  (a departure from the owner's 11-11 brief, the owner's to adopt); `pagehide` beside `visibilitychange`.
  KEEPALIVE's advocate (§3.2, 2026-11-14): Chromium keeps a keepalive past the renderer only from the page ("KeepAlive
  is not yet supported in web workers"), Gecko from both; so the safety report goes from the worker at once and from
  the page at hide until confirmed, deduped by a `reportId`.
  SESSION's advocate (§3.3, 2026-11-14): the downloader worker owns the session and spawns the decoders, so the safety
  report never touches the page; a bidi stream per record, acknowledged after the server's append; records sent at
  once and held until acknowledged. Left: nothing outlives the document on any engine (the session is reset at its
  end), and a load whose session never opens reports nothing.
  RECEIVER's advocate (§3.5, 2026-11-14): its own Rust process from crates already locked, not the OpenTelemetry
  Collector (beta webhook receiver, alpha file exporter, no field check); fields checked against one
  `report-fields.json`, UID-shaped runs scrubbed, `204` after the write; the join and dedup at read, for NGINX alike.
  NGINX's advocate (§3.5, 2026-11-14): the plan's log line was not JSON (checked on nginx 1.24), now the body as a JSON
  string beside `$content_length`; the body read early with no hop on nginx ≥ 1.31.5 (`client_body_early_read`), the
  hop on 1.29; a file per kind; the `204` precedes the line, and the error log names the client.
  The protocol (§7, 2026-11-15, pre-registered, nothing run): nine arms (`off`, `off′`, each carrier × its timings),
  cells D (delivery by nine endings), L, C, Y, R, bars and predictions per arm; SESSION predicted to fail D8 (no
  session) and BEACON/KEEPALIVE-H the visible kill. Levers checked on the host: Chromium only by raw CDP (a Playwright
  page never hides or enters bfcache); Firefox 159 and WebKitGTK 2.52.6 hide and bfcache, their renderer kills not
  yet checked. Phone endings written as asks in the phone protocol.
  The run (REPORT-RUN, 2026-11-16 to 11-18, Chromium 153 only, cell D only, loopback, D6 not run; report-plan.md
  §Results): every HTTP arm passes the safety and load bars in every ending that carries them; SESSION fails D8's safety bar (as
  predicted) and SESSION-H the load bar on navigation; every arm delivered the safety report in D5a. Owed:
  REPORT-VERDICT-REVIEW.
  The verdict review (2026-11-18, report-plan.md §Verdict review): rows recomputed, all agree; BEACON-H/Y and
  KEEPALIVE-H/Y pass cell D (provisional: L, C, Y unbuilt), the Y timing leading by 50 points; BEACON-Y against
  KEEPALIVE-Y, rule 3 and the receivers not decided. D5's kill is timed from the page's send, not the mismatch, so
  D5a never tested its race. Owed: D5 retimed, cells L, C, Y, R, D6, Firefox and WebKitGTK.
* **The demo check's worker-view flake**, 2026-11-20 ([`../reviews/worker-flake.md`](../reviews/worker-flake.md)):
  reproduced 1 in 100 on `dbts_a1-q8-g16-cut`; the check read the on-demand count before the view worker's progress,
  posted at most every 100 ms, had come. The product is right; the check now reads it once it has come (#419, draft).

## PRs

| PR | what | state |
| --- | --- | --- |
| #426 | UNIFIED-SIMPLIFY, 2026-11-22: P9's moves (the depth cut in `decode/`, one clock helper, the store worker as `client/view/store-worker.js`); P11, S6 found landed; S7 and P3's residue wait on their pages | draft into `claude/unified`; review owed (UNIFIED-SIMPLIFY-REVIEW) |
| #367, #250 | the demo tip into `claude/core`, then `claude/core` into `main` | open; the owner's word |
| #382 | the unified branch's review record | open |
| #401 | stage A of the merge queue: the client line's 62 branches into `claude/merge-a-client` (2026-11-15), the gate and `demo-check.mjs` green; reviewed 2026-11-15, no blocker (`direction`'s line-doc sections owed to the plan's §6 item 5) | draft |
| #439 | `readMin`'s cut-stream fix `4019518a`, lost at `dd681539` (stage B2), restored with its dispatch clause (2026-11-23); its committed bundle rebuilt to its pin, gate green (2026-11-24) | draft; review owed (READMIN-RESTORE-REVIEW) |
| #370 | the client load report | draft; review owed |
| #368 | the integrity and coding-error check on the label ([`codecs.md`](codecs.md#optimal-quality) §Optimal quality) | draft; the owner's |
| #429 | the frame's fault model, theory ([`../client/evidence/integrity-model.md`](../client/evidence/integrity-model.md)) | draft; reviewed, fixed, re-reviewed: no blocker open |
| #369 | a separate proposal, kept out of the unified branch | draft |
| #298 | the asking patterns ([`../client/evidence/what-a-view-asks-for.md`](../client/evidence/what-a-view-asks-for.md); the ADR is on `claude/core-asking-plan` only) | proposed |
| #285 | the cache's writer arms, run: no arm passes on either engine | open |
| #425 | OpenJPH 0.31.0 → 0.33.0 in the client's decoder (upstream's CVE-2026-111151 fix), rebuilt from its pins, the same samples on 50 codestreams (2026-11-21); the ingest's encoder stays 0.31.0 | draft; the owner's merge |
| #289, #299, #302, #303 | a second fold; a frame decoded twice; a repaint before the frame is held; the one-pass AV1 merge | open, not in `core` |

## Owed runs

* **The next phone round**: its amendment written by a session that will not run it ([`../devices.md`](../devices.md)
  §7), recording the decoder route and per-frame arrivals and varying the decoder count; it decides which view is the
  target and what bounds a fill.
  2026-11-15: its protocol is `claude/phone-protocol:docs/phone-rows/next-round.md`; its one-press runner is built
  and tested headless on `claude/phone-round` (`lab/devices/README.md` §The round, RUNNER-AUTO), no phone yet; it
  waits for PHONE-LEVERS (cell 1's bench, C2, the decoder count) and a dry run.
  Reviewed 2026-11-15 (`docs/reviews/phone-round.md`): three blockers (a throw after the fill and a server that never
  answers each stop the round; §3's stopping rule not built). Fixed 2026-11-16 (RUNNER-AUTO-FIX, PR 400 §Fix): a
  post-fill throw or hang fails its load, a block that cannot start fails its loads and the round goes on, per-cell
  budgets stop only loads not started. Re-reviewed 2026-11-16 (`docs/reviews/phone-round.md` §Re-review): blockers 1
  and 3 closed; 2 open for servers ready by a printed line (`readyS` does not bound `wait_line`, so a silent QUIC
  server still stops the round unrecorded). Third fix round, the owner's yes (2026-11-16): fixed 2026-11-17
  (RUNNER-FIX-2, PR 400 §Fix 2): `readyS` bounds a printed line too; re-reviewed 2026-11-17 (`docs/reviews/phone-round.md`
  §Re-review 2): closed, no blocker open; PHONE-LEVERS next. Built 2026-11-18 (PHONE-LEVERS, PR 400 §Levers;
  `lab/devices/README.md` §The round): `?decoders`, arm C2's `?exactFill`, cell 1's `?bench`, `roundOrder` with cell
  1 and its drift check; tested headless on the synthetic pair, no phone. Reviewed 2026-11-18
  (`docs/reviews/phone-round.md` §Levers): two blockers, both untested claims (a frame not exact fails no tested load;
  the bench's time pinned only by `> 0`). Fixed 2026-11-18 (PHONE-LEVERS-FIX, PR 400 §Levers fix): a wrong-digest
  exact series fails a bench load and a C2 load by name; the bench's frame time and span pinned to its decoders'
  stamps; minors 3 and 7 (C1 presses Lossless in `roundOrder`). Re-reviewed 2026-11-18 (§Levers re-review): both
  blockers closed, each revert or mutant failing its claim; no blocker open, so PHONE-RUN-OWNER's need is met; the dry
  run next.
* **The delivery comparison**: recorded in [`../client/design.md`](../client/design.md) §Open with its theory; its
  protocol is not written. The link profiles and each arm's regime, theory only, 2026-11-14:
  [`../transport/link-profiles.md`](../transport/link-profiles.md) — the view decode-bound above ~83 Mbit/s, HTJ2K
  wire-bound below ~470–660 if its unmeasured phone decode keeps the cloud's ratio; that decode is the first phone cell.
* dav1d fetched only where WebCodecs refuses (a protocol with an A/A arm, not started); a wake before `l` asks (its
  phone row); the WebGL painter on a real GPU (the owner's machine); Firefox and WebKit.
* **The two on-demand mutants REVIEW-E2E2 left alive** (DEMO-CHECK-MUTANTS, 2026-11-20, *measured*, `dbts_a1-q8-g8-cut`
  only, one 4-core cloud container, headless Chromium on SwiftShader, loopback, 3 runs a cell): traced and closed.
  `wantFrom` asking `c + 8` on demand is dead code under `--view page` (the page's controller asks only the current
  frame, on a miss): equivalent there, killed under `--view worker` (32 frames, not 24). `show()` asking `want + 8` on
  a miss lands in group 1 at the open and in group 0 at the jump, so the final count stays 24 and the old check
  passes it; the new check (#418) fails it 3 of 3: before each on-demand step, the frames received may not
  exceed the groups the steps have reached. The same check also fails the other two mutants wherever the old one did.
  Not run: the other 19 series, `--link`, Firefox, a GPU, a phone.
* **Stale client code** (STALE-CODE, 2026-11-23, `claude/stale-code`): measured in headless Chromium, a page opened
  again runs a module older than the one served; `dev-server.py --revalidate` for the device round; the product's
  two ways out cost round trips or a structural change, so they wait for the owner
  ([`../client/evidence/stale-client-code.md`](../client/evidence/stale-client-code.md)). Reviewed 2026-11-23 (PR 437
  §STALE-CODE-REVIEW): no blocker, both tables reproduced. Every round dev server runs with it (`313ad1b55`); since
  2026-12-04 each load's code is recorded (`--served`) and read by `round_read.py`, which names a file not the plan's
  commit's (a dirty tree passes the `HEAD` check) or a load that asked for none; headless, 17 of 17 loads asked for all
  their code ([`../phone-rows/round-2.md`](../phone-rows/round-2.md) §1).
* Each of the view worker's open questions ([`../client/design.md`](../client/design.md) §Open) has its deciding run
  in its evidence file; none is queued.

## Waits for the owner

Whether the product's modules are revalidated on every open (`no-cache`, one line) or served under a build key, now
that a browser can run older client code than the server serves for a tenth of the build's age (2026-11-23,
[`../client/evidence/stale-client-code.md`](../client/evidence/stale-client-code.md)).
Any merge, close or removal (the frame clock's: `git revert 24b80bcd`, [`release.md`](release.md) §Open 7);
which view is the target; the contradictions the fold left open ([`../client/design.md`](../client/design.md) §Open: the
stride ADR against never skipping, the cache file's questions 3 and 4); the coded-bytes digest; turning the cache or telemetry on, and telemetry's rate, sink and retention; a series
without digests; whether one re-ask of a lost ask is enough (#378); cell 3's guard form before the next phone round (#359);
whether an 8-bit view at 1.14–1.86× the bytes is worth a checked hardware path (#389); the settings awaiting a default ([`../client/design.md`](../client/design.md) §Open); anything
structural.

## Pointers

`client/README.md` (§Optimal quality, exact on request; §The viewer), `docs/CLIENTS.md`, `docs/WIRE.md`, `docs/decode/`;
the browser decode reference, [`../decode/browser.md`](../decode/browser.md) and
[`../av1/webcodecs-profiles.md`](../av1/webcodecs-profiles.md) (#339, sources only, checked 2026-11-10);
[`../adr/exactness-in-production.md`](../adr/exactness-in-production.md), `claude/telemetry-client:docs/adr/telemetry-in-production.md`;
`docs/reviews/view-worker-check.md`, `docs/reviews/freeze-e2e.md`, `docs/reviews/experiments-off.md`;
`claude/phone-rows:docs/phone-rows/README.md`, `claude/phone-rows:docs/reviews/phone-blind-read.md`,
`claude/proposals:docs/lines/proposals.md`, `claude/lines-ready:docs/reviews/lines-ready.md`; the work ledger,
`claude/work-ledger:docs/queue/`.

## Devices: runs on real phones and machines

Folded here from `devices.md` on 2026-11-24 (LINES-FOLD); its history is in git.

The device kit (`lab/devices/` and what it runs) is kept and maintained: no cleanup, removal or IMPROVE row touches it but to maintain it.

Last verified 2026-11-15 against `claude/work-ledger` `3db8116a` (the queue files and status files named below),
`claude/phone-protocol` `04797972`, `claude/hw-probe` `af4b6aeb`, `claude/phone-rows` `1354e67f` and
`claude/docs-client`. The product: [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §The product. The plan and every
reading of a device run: [`../devices.md`](../devices.md). The device kit: `lab/devices/` (its README).

### Devices: goal

Measure on real devices what containers cannot (a phone's decode, its hardware paths, a radio link), with one press
from the owner and no hands after, so every run is comparable and no valid load is lost.

### Devices: who does what

* **Coordination** (what to test, rows commissioned, results read into the subject docs): the device coordination
  session, from this file; any session can take it over from here.
* **Protocols**: written by a cloud session that will not run them, then reviewed by another.
* **Builds** (the runner, the lab levers): cloud rows, tested headless in the container, then reviewed.
* **Runs on the owner's phone and laptop**: a local session, briefed narrowly (PHONE-PROBE-RUN, PHONE-DRY-RUN, the
  round). The probe's local session `phone-tests` has ended: the probe is built and reviewed.

### Devices: in flight

**ROUND-3, the rest** (2026-12-03, DEVICE-ROUND-3-PLAN, planned, nothing run): [`../phone-rows/round-3.md`](../phone-rows/round-3.md) plans what follows the release's cells (`claude/device-round-3`): the three deliveries on two volumes, a reader's pace from the wire, the view's fill levers, groups again after SCROLL-BACKLOG, the panel's and the store's costs, a full store; the exact frame's stages and memory on every open. It needs one harness row (DEVICE-KIT-NEXT, proposed, not queued) and runs in two sittings, home Wi-Fi then a mobile network.

**PHONE-ROUND-2** ([`../phone-rows/round-2.md`](../phone-rows/round-2.md), branch `claude/phone-run-2`; its history
before 2026-11-30 is in git as `docs/lines/devices.md` on that branch, the round's reviews in round-2.md itself). The
2026-11-22 round's read: [`../phone-rows/next-round-results.md`](../phone-rows/next-round-results.md) (cell 3: the worker
view faster on busy cine, 24 of 24 pairs; everything else no difference). 2026-11-24 to 11-25: prepared, reviewed three
times, R-B1's step half left open. **2026-11-30, made ready** (PHONE-ROUND-2-READY, round-2.md §Round 2 on 2026-12-01):
`claude/eval-release` merged in (PR 378's re-ask and the lab's seams the only product differences); R-B1 closed (cell M's
steps from the frames a fill holds); cells 3 (32 pairs), W (window and level dragged during the fill, 16 pairs) and M
on the phone, cell D (cell 3 on the laptop's own Chrome, 32 pairs); every load times the view's own thread; the
decision rule written before the run, `round_read.py` applying it (round 1's table reproduced). The round runs on
2026-12-01, the owner's (VIEW-DECISION). **2026-11-30, reviewed** (PHONE-ROUND-2-READY-REVIEW, round-2.md §Review 3):
cell S added (the phone's OPFS writes during a fill, coded against decoded frames, 18 loads after M; the queue's
item 6, its review the owner's read); the merge, R-B1, cell D and the rule hold; one blocker, B1 (GNOME suspends the
laptop after 15 idle minutes in step 3), to PHONE-ROUND-2-READY-FIX by 12-01 10:00. **2026-12-01, fixed**
(PHONE-ROUND-2-READY-FIX, round-2.md §Fix 3): B1, the laptop held awake from step 2 to step 6 (GNOME's session lock
around logind's: GNOME asks its session, not logind, before it suspends); m1, cell D's renderer checked on its first
load; m2, cell D run at the phone's code; the owner's tie rule, a tie picks the view worker unless round 2 shows a
worker cost (idle frame change, cell M's memory), in the rule and `round_read.py`. **2026-12-01, re-reviewed**
(PHONE-ROUND-2-READY-FIX-REVIEW, round-2.md §Re-review 3): B1, m1, m2 closed; the round runs as written; one blocker,
the tie rule's text against `round_read.py` (a phone tie with a desktop page), to PHONE-ROUND-2-READY-FIX-2 by 12-01 12:00.
**2026-12-01, fixed again** (PHONE-ROUND-2-READY-FIX-2, round-2.md §Fix 4): the rule's text reads as `round_read.py`
(a phone tie beside a desktop page picks the page view: the coordinator's reading, for the owner's confirmation);
cell D's renderer wait ends with the round, its software exit written; the GNOME line; n1-n4. To its review by 12:00.
**2026-12-01, re-reviewed** (PHONE-ROUND-2-READY-FIX-2-REVIEW, round-2.md §Re-review 4): no blocker; text, table and
`chosen` agree on all 72 phone-desktop pairs; the round is ready to run from step 0. For the owner: the reading, m1
(a guard the worker wins reads *not decided*), 256 MiB. The owner, 2026-12-01: the reading yes; m1 a tie; 256 MiB kept,
cell M's memory reported in full.
**2026-12-01, run** (VIEW-DECISION, the owner's; rows [`../phone-rows/raw/2026-12-01/`](../phone-rows/raw/2026-12-01/),
`daa20567d` and `a733fb701`; the laptop wired as written, its tool differences in
`lab/devices/README.md` §The round): the phone's 122 loads and cell D's 64 each `ok`, cell D on the GPU. Android
killed cell M's renderer twice (after loads 99 and 102, the phone 9.3 and 7.7 GB into swap); each restarted with
`--from`, no load lost, loads 100 and 103 each on a fresh renderer, 101–102 on 100's (*corrected 2026-12-03*,
ROUND2-MEMORY-READ: the `.stat` reads' pids; this read "100–103 on fresh renderers"). **The read** (`read.txt`, the rule as written): busy cine
*worker better* on the phone (−6 frames of 100 [−9, −6]) and the desktop (−5.5 [−6, −4]), every other judged measure a
tie but two guards *not decided* (the phone's first picture, cell W's fill, recorded only); both devices *worker*,
**the view worker, for both**. Under the owner's m1 (`read-guard-tie.txt`, `44b7a8de3`, test first, mutated): the same,
with cell M's memory per load and process (every pair worker − page −2.1 to −3.9 GB, worker loads first on each
renderer). Cell S: `coded` kept up (9.9 MB/s, 1 frame behind at the fill's end), `decoded` did not (127 MB/s, 40
behind, 4.2 s drain, fill +186 ms on `none`), as predicted. *Found, not fixed*: `firstPicture` counts from the
navigation, which after a relaunch includes `round.py` holding `/next` for the gap (`round.py` before `load opened`),
so the phone's page median reads 10.5 s; timed as round 1 did (first label after the load's first record) it is 638 ms,
worker − page +0.8 [−12.7, 18.9], a tie (*derived* from the rows, not in `round_read.py`). The decision is the owner's.
**2026-12-03, fixed** (ROUND2-HARNESS-FIX, `e0bbc275b`, test first, four mutants caught): `round_read.py` times the
first picture as round 1 did, from the load's first record, and `beacon.js`'s `firstPicture` carries no `ms`. Round 2
re-read (`read-first-picture.txt`, *measured* rows, *derived* read): the phone's cell 3 first picture 638 ms, worker −
page +0.8 [−12.7, 18.9], a **tie** (was *not decided*); cell W's 710 ms, −18.5 [−39.1, 19.4] (recorded only); the
desktop's cell D 198 ms, +2.2 [−0.7, 5.2] (was 1838 ms, already a tie). Every verdict as before: the view worker, for both.
**2026-12-03, memory read** (ROUND2-MEMORY-READ, findings in `claude/work-ledger:docs/queue/ROUND2-MEMORY-READ.md`; rows
*measured*, causes *theory*): holding the whole series, worker and page use the same renderer memory (cell 3 +7 MiB on
1 516, 32 pairs; cell W +54 on 1 641, 16 pairs; fresh renderer each). Cell M's 2.8–7.6 GB follows its window, not the view:
the cine slides a 16- or 24-frame window over 50 frames, each decode a new `SharedArrayBuffer` that V8 does not count
toward a collection. Each "after-k" snapshot is taken with load k still live (`round.py` `advance`). The kills' reason is not
in the rows; round 1's +1.45 GiB is not reproduced. The separating cell (M2: fresh renderer, cine off, `transfer`) is in
that file, for the next round.
**2026-12-04, the middle-band phone's bench built** (MIDDLE-PHONE-BENCH, `claude/middle-phone-bench`, draft PR into
`claude/phone-run-2`): cell 1 and `route-policy.md` §6's split arm from static HTTPS (`../../lab/devices/README.md` §Cell 1
from static HTTPS), tested in headless Chromium only. Owed: its review (MIDDLE-PHONE-BENCH-REVIEW), then the run on one
middle-band phone through a device cloud, the owner's account (round-2.md §Middle-band phone).
**2026-12-05, its review**: one blocker, a split arm's sets each timed over their own span (the set that ends last read partly alone), and three should-fix; PR 489's §Review. Owed before the phone: MIDDLE-PHONE-BENCH-FIX and its review.
**2026-12-06, its fix** (MIDDLE-PHONE-BENCH-FIX, PR 489): a split arm read over the window both sets decode in, *better* only when both rates hold, a warm-up before the clock, rows savable from the first, the OS version on the recorded list. Owed: its review (MIDDLE-PHONE-BENCH-FIX-REVIEW), then the phone.
**2026-12-06, its fix's review** (PR 489 §Fix review): the review's points closed, the common window re-derived by separate code and matching; one new blocker, the gate's static dry run flaking (2 of 19 runs: on the synthetic pair a set can end before the other's first frame). Owed before the phone: MIDDLE-PHONE-BENCH-FIX-2 and its review.
**2026-12-06, its second fix** (MIDDLE-PHONE-BENCH-FIX-2, PR 489 §Fix 2): a split whose sets share no window names the rate it lacks instead of a verdict, and the dry run asks a verdict or that lack, checked against the rows; 20 runs of `round_headless.sh --static` green, 8 through that path. The reading also prints rep 0 against the later repetitions, the fewest frames in a window, and the live line over the window. Owed: its review (MIDDLE-PHONE-BENCH-FIX-2-REVIEW), then the phone.
**2026-12-06, its second fix's review** (PR 489 §Fix 2 review): B2 closed (20 dry runs of its own green, 4 through the empty-window path), the `null` test's mutant killed; one new blocker, B3: a split row with no common window still counts its HTJ2K frames in the together median, and `fewest` reads 0 beside it. Owed before the phone: MIDDLE-PHONE-BENCH-FIX-3 and its review.
**2026-12-06, its third fix** (MIDDLE-PHONE-BENCH-FIX-3, PR 489 §Fix 3): a split row counts in the together rates and in `fewest` only when every set has a frame in its window, so both together medians come from the same rows; `fewest` per set; the dry run accepts a lack when any set of the row has none. Plan test green, its four mutants and the dry claim's killed; 5 runs of `round_headless.sh --static` green, 1 through the empty-window path. Owed: its review (MIDDLE-PHONE-BENCH-FIX-3-REVIEW), then the phone.
**2026-12-06, its third fix's review** (PR 489 §Fix 3 review): no blocker, B3 closed (the test's rows re-derived by hand: both together medians from the same rows, HTJ2K 15 ms, `fewest` {htj2k 25, view 10}); 7 of 9 plan mutants killed, 2 equivalent or pre-existing; the dry claim's mutant killed in the 4 of 12 runs that met an empty window; 5 runs of `round_headless.sh --static` green, 1 through that path. One cosmetic point (the live line's frame count beside "-"). Owed: the phone.

The next round's path, in order:

```text
PHONE-NEXT-PROTOCOL-FIX ─▶ RUNNER-AUTO ─▶ PHONE-LEVERS ─▶ PHONE-DRY-RUN ─▶ the round
  (+ re-review)            (+ review)      (+ review)       (local)          (owner's press)
PHONE-PROBE-RUN (local) and the MOBILE-DECODE rows run beside it; the latter may add cells to the round.
```

| item | where | state |
| --- | --- | --- |
| the protocol's review fixes: nine findings, one blocker (the wake lock is released at each load's navigation; the fix keeps the screen on through Android's stay-on setting, from the laptop) | `claude/phone-protocol:docs/phone-rows/next-round.md` (PR 359), PHONE-NEXT-PROTOCOL-FIX, then its re-review | queued |
| the one-press runner (§10 items 1–5): `GET /next`, failures recorded and passed, the wake lock recorded, the laptop's script, the beacon's new fields, the busy lever; the 11-11 pieces carried by hand | `claude/phone-round` from `claude/hw-probe`, RUNNER-AUTO, then its review | queued, after the fix |
| the levers the client lacks (§10 item 6): arm C2, the decoder count per load, cell 1's in-memory decode bench | `claude/phone-round`, PHONE-LEVERS, then its review | queued, after the runner's review |
| the probe on the phone, the phone's AV1 codec list, whether `logcat` names the component and `adb` reads Chrome's `/proc` | local, PHONE-PROBE-RUN; the probe `claude/hw-probe:lab/devices/` (PR 393) | waits for the phone on the laptop |
| the web's mobile decode options (amendments 19, 20), which may add cells to the round | `claude/mobile-decode`, MOBILE-DECODE-OPTIONS (claimed 2026-11-15), five MOBILE-OPT rows, the comparison and its review | running |

Rows and their briefs: `claude/work-ledger:docs/queue-client-2026-11-14.md` (§The device round's rows; amendments 5,
7, 10, 11, 14–20 bind device work); status files `claude/work-ledger:docs/queue/<ROW>.md`.

**Landed since 2026-11-14**, each read into its subject doc: the hardware decode sources re-checked (PR 387); the
depth cut to 8 bits, theory and measured (`claude/depth8`); the 10-bit hardware routes and their review (PR 392,
[`../decode/hardware-10bit.md`](../decode/hardware-10bit.md)); the probe, built and reviewed headless, software only
(PR 393). The probe review's finding, *measured, cause not traced*: every RGB `copyTo` and WebGL2 read fits
studio-range expansion even where the frame says full range, so the probe's RGB and paint "exact" counts measure
range, not precision.

### Devices: rules for a device run

* One press at the start, nothing after; the screen kept on and the page visible; counted cells only where no hand
  is needed (Wi-Fi with the server wired; the tether only if its switch is scripted).
* Never toggle USB debugging or tethering during a round (the tether comes back on a new address); start the `adb`
  server once per round (each start asks the phone's authorisation again).
* The run's commit is the tip of the branch under review, pinned and checked before the first load.
* A stopping rule counts wall-clock time; no load that ran under the protocol's conditions is excluded.
* Every outcome recorded as it is (an error's name and message, the route taken), never "did not work".

### Devices: open, for the owner

* **Cell 3's guard** (the protocol review's finding 2): whether the worker view is worse only past a stated
  first-picture cost, or whether the first picture alone may reject it. Chosen before the round starts.
* **The run commit's merges**: PRs 376 and 378 (the two 11-11 phone failures) and `claude/phone-round` into the
  unified client. Without 376 and 378 their failure modes are excluded by name (`next-round.md` §1).
* **`lab/phone/`**: merge `claude/phone-rows` into the runner's branch to keep its history, or carry its pieces by
  hand (the default until a word; RUNNER-AUTO does so).
* **A dedicated row for 10-bit hardware routes**, proposed, not queued: every route to a checked 10-bit hardware
  frame, sourced and ranked, each with a probe cell (WebGPU multi-planar import with a GPU-side hash, the `copyTo`
  re-layout, the native client's planes). *Corrected 2026-11-17:* queued by the owner 2026-11-14 (10 bits on hardware
  the goal, 8 bits the fallback), done and reviewed 2026-11-15 (`claude/hw10-routes:docs/decode/hardware-10bit.md`,
  #392): no shipped browser route serves it; its first ask, the phone codec's `P010`, is the probe run's.
* **The one-press runner's third fix round**: the owner's yes, 2026-11-16; its blocker closed 2026-11-17 (#400), so the
  client's levers (PHONE-LEVERS) come next, then the dry run.
* **The 220-level checked hardware view** (studio range, 16 to 235) may be explored further (the owner, 2026-11-16):
  its cells are asks in `claude/phone-protocol:docs/phone-rows/next-round.md`.
* **The 11-11 run's reading**: the six-octet reading is of record (the owner, 2026-11-14); whether the two failures
  under `bbr` withdraw it.
* **A cellular arm** only if a server the phone reaches over the Internet is in scope.

Answered 2026-11-15: a native client as the 10-bit hardware route is paused; the web's mobile options come first
(amendments 18, 19).

### Devices: pointers

The last run: `claude/phone-rows:docs/phone-rows/README.md`, `claude/phone-rows:docs/reviews/phone-blind-read.md`;
its state and lessons: `claude/work-ledger:docs/queue/PHONE-RUN.md`. The next round:
`claude/phone-protocol:docs/phone-rows/next-round.md`. The link it measured:
[`../transport/transport-conclusions.md`](../transport/transport-conclusions.md) §1. What bounds a phone's fill:
`claude/fill-split:docs/phone-rows/README.md` *What bounds a fill*. Hardware decode:
[`../decode/hardware.md`](../decode/hardware.md), [`../decode/hardware-10bit.md`](../decode/hardware-10bit.md).
Target links: [`../client/evidence/which-links-a-phone-meets.md`](../client/evidence/which-links-a-phone-meets.md),
[`../transport/link-profiles.md`](../transport/link-profiles.md).
