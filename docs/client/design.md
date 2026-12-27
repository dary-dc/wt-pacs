# The client's design

The browser client as it is designed now. What the product is for: [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §The
product. Its picture, box by box with costs and open questions: [`design.html`](design.html). The reasons and numbers:
[`evidence/`](evidence/), one file per question; the work in flight: [`../lines/client.md`](../lines/client.md).
Rewritten in place when a result or a decision moves it, never appended to (`CLAUDE.md` §Docs).

## What it is

```
page (UI only) ── show(i) · exact · setDisplay · play · pause ──►  view worker
               ◄── shown {i, exact, quality} · progress · withheld · waiting · failed {scope, reason} ──
                                                                 ├ controller    what to want, in what order; the cine's timer
                                                                 ├ frame store   memory → downloader
                                                                 └ paint module  WebGL2, the VOI table, display state
downloader worker ◄── want {ordered misses} · ack ──────────────── frame store
  session · a record per owed frame · the cache of coded frames (OPFS) · the wire
  └ decoders (nested workers) ── frame {ArrayBuffer, transferred; exact} ──► frame store
exact frames: entries N.. of the view's session, one decoder of their own ── the exact frame ──► the store, in its slice's place
```

| module | owns | where it runs (one view since 2026-12-02, [`../lines/client.md`](../lines/client.md) §One view) |
| --- | --- | --- |
| downloader | the session, a record per owed frame, survival, the cache of coded frames, the wire; the want's misses read from the cache or sent as asks or runs | its worker, started and dialled by the page |
| decoders | decode; the XXH3-64 check against the ingest's digest; the samples written once | nested workers of the downloader |
| controller | the current frame, the want and its order, the cine (on the view worker's own timer), the quality label | the view worker |
| frame store | where a frame comes from: memory, then the downloader; acks a frame once held | the view worker |
| paint | WebGL2, the VOI table, window, invert, pose | a module of the view worker |
| pairing | an optimal-quality series and its exact series, refused by name unless of the same source; in the page it holds the lossless button, not the first picture | the page (`viewer/pair.js`) and where the demo's series are stored (`scripts/pair-check.mjs`) |
| load report | *proposed, not built* (#370): a sampled record of a page load, rate 0 by default | the page |
| safety report | *decided 2026-11-14, not built*: every exactness failure, never sampled | the page |
| checked as coded | *proposed, not built* (#368): the optimal-quality frame checked against its coded reconstruction | the decoders | the same |

Built: one view, the view worker (the page view removed 2026-12-02, its last commit tagged `view/page-last`), the
pairing, WebCodecs first for AV1 with dav1d-WASM after a refusal, the label and the exact frame on request. The cache
of coded frames, in the downloader, on by default (2026-12-01). Pixels cross in a transferred `ArrayBuffer` by default
since 2026-12-03 (`pixels: "shared"` is the lab's old arm, [`evidence/navigation-memory.md`](evidence/navigation-memory.md) §7).
The cine runs on the view worker's own timer (`client/view/clock.js`), its one tick source: `raf`, `channel` and `wait`
were deleted 2026-12-22, unrun since 2026-11-19 (last at `b1c7a996f`), and the page's posted ticks 2026-12-25. Not built: M5's ring of frame slots, proposed for the owner and in no setting of the client; its status:
[`evidence/speed-of-the-assembled-design.md`](evidence/speed-of-the-assembled-design.md). Native has the same modules
on threads ([`../native/README.md`](../native/README.md) §Built). The page's code: [`../../client/README.md`](../../client/README.md).

## Rules

* One owner per frame: the downloader owns what is owed (asked, in flight, decoding, unacked), the store what is held; it changes owner at the ack.
* No frame is lost silently: a crash, an unreadable delivery or a decode that never returns ends in a re-decode or a loud failure.
* A group broken mid-way (G > 1: its decoder lost, a decode failed) is decoded again from its keyframe on a new decoder, once a group a visit: [`../reviews/hidden-page-decode.md`](../reviews/hidden-page-decode.md) §3.
* The controller decides what is wanted; the store decides from where; only the store sends the view's downloader a want (the controller asks the exact frame itself, `#fetchExact`, as entry `N + i` of the same downloader, and reads the counters for `?telemetry=1`).
* The want stays ordered down to the wire; the server does not reorder ([`../adr/reject-server-ordering.md`](../adr/reject-server-ordering.md)).
* A frame is (series, index, metadata version); the generation steps only when the series or its version changes.
* A frame leaves memory only over the byte budget (256 MiB of decoded frames by default, [*M, the budget*](evidence/what-a-view-asks-for.md)), farthest from the current frame first; the fill stops at the window, so nothing it asks is let go on arrival, and a frame let go is read from the downloader's cache when wanted again.
* No frame or pixel reaches the page (the downloader's port only passes through it, page to view worker); VOI is part of paint.
* The cache is the downloader's: a frame it keeps is never asked of the wire again, on any of the four ways a record is made (a want, a fill, an ask, a decoder lost), and nothing waits on its writes.
* An exact frame is checked against its ingest digest before it is handed on; a frame not checked `true` is never shown as exact.
* A mismatched exact frame is decoded again, then blocked, never painted, and the reader is told in its view: the slice clears, marked *NOT EXACT — <reason>, not shown*, and is not asked again in the session (*decided 2026-11-14, built 2026-12-05*, `controller.js` `take`).
* The cache keeps a frame's coded bytes once its decode did not fail (`true`, or `unchecked` for the AV1 view: provisional, the owner's answer pending, [`cache-plan.md`](evidence/cache-plan.md) §11.11 question 3) and re-checks their XXH3 on read; an exact frame is checked again by its decode; a failed read is a miss, asked once.
* An optimal-quality frame is `unchecked`; *✓ Lossless* is shown only on the paint of an exact frame checked `true`.
* A slice asked exact has one picture, the exact one: once checked, its exact frame takes the slice's place in the store, its view frame let go and never painted again (*changed 2026-12-03*, Amendment 13; it was held beside the store, never in it, until the reader left the slice); its exact series' downloader keeps its coded bytes like any other (Amendment 1, 2026-11-30: "I don't see a reason why not to cache the lossless frame too").
* Every option still under investigation is a setting whose default is the tip's behaviour, until its rule decides it.
* Lab settings never load in a product module, and the web image refuses them by name.
* The reader's controls answer from the view's creation, before the dial and the pairing settle: a picture painted early, from the cache, steps at the first key ([`client/viewer/early-key-check.mjs`](../../client/viewer/early-key-check.mjs)).
* A page left (`pagehide`) closes its sessions, the page to each downloader directly; one restored from the back-forward cache reloads ([`../transport/evidence/admission.md`](../transport/evidence/admission.md) §2026-12-22).

## Decided

The owner's unless marked *the rule* (a pre-registered rule, measured). Evidence paths are under `evidence/` unless
they start with `../`.

| choice | date | evidence |
| --- | --- | --- |
| An unsplit unsigned plane with no offset leaves the decoder by a native copy a row, then its range (the native pack), on WebCodecs and dav1d-WASM; the copy buffer stays fresh a decode (*the rule*: no regression, A/A resolved) | 2026-12-05 | [`copying-a-frame-out-of-the-decoder.md`](evidence/copying-a-frame-out-of-the-decoder.md) §3.5 |
| An OPFS cache for both web clients, no re-decoding (*superseded 2026-11-30*: re-decoding from local coded bytes is allowed for the cache, Amendment 1, "Yeah. At this point, we don't know which one is going to win") | 2026-10-10 | [`cache-in-opfs.md`](evidence/cache-in-opfs.md) |
| The cache keeps coded bytes, in the downloader, OPFS by `createWritable` a file a frame, memory where refused, no eviction; decoded frames measured as an arm later | 2026-12-01 | [`cache-plan.md`](evidence/cache-plan.md) §11, built §11.15; its pass over the want only on need, §11.17, and no further than the decoders take, §11.18; the rest located, not cut, §11.19 |
| The page stays in the pixel path unless a measured cost says otherwise; the checks stay on, the cache read's re-check included | 2026-10-11 | [`page-out-of-pixel-path.md`](evidence/page-out-of-pixel-path.md) §8 |
| One media reader, the default: the BYOB `readMin` and the lab's `startOnNeed` removed, with their clauses and their lab arms | 2026-12-25 | [`../CLIENTS.md`](../CLIENTS.md) §Reading a frame whole; [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §How many |
| The downloader re-asks the rest of a fill on the asked frame's head (`refill: "head"`); *the rule* | 2026-10-15 | [`re-asking-the-fill-after-an-ask.md`](evidence/re-asking-the-fill-after-an-ask.md) |
| Two product clients, TS and WASM | 2026-10-16 | [`../CLIENTS.md`](../CLIENTS.md) |
| The page names its client and transport in its HTML; a trusted deployment reads no transport file (not built here) | 2026-10-19 | `claude/page-without-transport-file:docs/CLIENTS.md` |
| Client telemetry is for production too, sampled | 2026-10-23 | [`what-a-load-report-sends.md`](evidence/what-a-load-report-sends.md) |
| The view worker's shape: frames never return to the main thread; VOI part of paint; paint first; the store never decides a paint and alone asks the downloader | 2026-10-28 | [`view-worker-design.md`](evidence/view-worker-design.md) §Target |
| A switch keeps the paint's textures while the frame's size and format hold, and its window table while its key (the window, photometric, rescale, the frame's bits, sign, components and depth cut) holds: 1 table and 3 textures a session (built on `claude/paint-reuse`, not merged) | 2026-12-22 | [`paint-reuse.md`](evidence/paint-reuse.md) |
| The red team's revision: an ordered want, versioned frames, credits (*not built*: no count of dispatched unacked frames; a decoder takes at most two at a time, `perDecoder`, freed at its `done`), writes off thread, one `failed {scope, reason}`, eviction only over budget | 2026-10-29 | [`view-worker-design.md`](evidence/view-worker-design.md) §Review: the red team |
| The ring of slots is a merge candidate once its mechanism is understood | 2026-10-30 | [`frame-memory-ownership.md`](evidence/frame-memory-ownership.md) *How the ring works* |
| Build the core architecture with the simple cine only, on one branch; every option a setting defaulting to today | 2026-10-30 | [`speed-of-the-assembled-design.md`](evidence/speed-of-the-assembled-design.md) §The core, assembled |
| `?view=page` stays the default: the view worker's first frame is later by ≥ 16.7 ms in five decided cells; *the rule* (*superseded 2026-12-01*: one view, the view worker, row below) | 2026-10-30 | [`page-out-of-pixel-path.md`](evidence/page-out-of-pixel-path.md) §7; [`view-worker-start.md`](evidence/view-worker-start.md) |
| Optimise for Chromium first; Firefox is a later goal | 2026-10-31 | [`page-out-of-pixel-path.md`](evidence/page-out-of-pixel-path.md) |
| The cache writer without its copy out of shared memory, and paint-first writing in what is left of the tick, are arms too | 2026-11-03 | [`cache-io-thread.md`](evidence/cache-io-thread.md) |
| Optimal quality plus the exact HTJ2K frame on explicit request; the residual dropped. The label says *Optimal quality* or *Lossless*, the latter only after the check passes; a developer overlay behind a toggle (*corrected 2026-11-30*: the label is the neutral *AV1 view*, row below) | 2026-11-09 | [`../../client/README.md`](../../client/README.md) §Optimal quality, exact on request |
| D > 10: the depth cut to 10 bits; D ≤ 10 coded at its own depth; a split into top and low streams discarded | 2026-11-09 | [`../av1/payload-format.md`](../av1/payload-format.md) §Depth cut |
| The phone: tethering for development and decode numbers, Wi-Fi for transport realism | 2026-11-09 | [`../devices.md`](../devices.md) §7 |
| AV1 only for cine-like series; no low-resolution preview (a preview is tiny or full size); XXH3-64 the frame check (*qualified 2026-12-01*: the resolution preview, a level never smaller than the screen, is one of the three deliveries, rows below) | by 2026-11-10 | `claude/work-ledger:docs/queue-2026-11-10.md` §Decided approaches |
| WebCodecs decodes the optimal-quality view; dav1d only after a refusal or a failed decode at ≤ 10 bits, the overlay naming the route and why | 2026-11-11 | [`../../client/README.md`](../../client/README.md) §Which decoder, per payload |
| The page view stays; which view is the target is decided after the phone runs (*superseded 2026-12-01*: one view, the view worker, row below) | 2026-11-11 | `claude/work-ledger:docs/queue-2026-11-10.md` |
| The optimal-quality series is always ≤ 10 bits on the product path; the stored form a lab option, never shown | 2026-11-11 | the same |
| The pairing's same-source check stays, in the ingest, with XXH3 (`sourceFingerprint`) | 2026-11-11 | [`../av1/payload-format.md`](../av1/payload-format.md) §Source fingerprint |
| A pair is refused where it is stored, with each bundle against its metadata; in the page its check holds the lossless button, not the first picture (the owner's, 2026-12-03) | 2026-12-04 | [`pair-check-place.md`](evidence/pair-check-place.md) |
| The quality mark: green beside *Optimal quality*, *Lossless* distinct, words always beside the colour; the status line opens by a tap (*corrected 2026-11-30*: the words are *AV1 view*) | 2026-11-11 | [`../../client/README.md`](../../client/README.md) §Optimal quality, exact on request |
| The application loads while the series loads, as when a reader opens a study's URL directly; no listing view | 2026-11-11 | `e5b20cba:docs/lines/optimal-quality.md` §Decisions, afternoon |
| AV1 tiles wait; HTJ2K with tiles and resolution levels matched to the screen, for DBT and other large matrices, is investigated and compared with this approach (*decided 2026-12-01*: the resolution preview, rows below; tiles still wait) | 2026-11-11 | the same; [`exact-frame-by-htj2k-layout.md`](evidence/exact-frame-by-htj2k-layout.md) |
| The integrity and coding-error check is a proposal (#368), the owner's to decide | 2026-11-11 | `claude/oq-integrity-build:docs/reviews/oq-integrity.md` |
| `cubic-restart` the default congestion controller; `bbr` and `bbr-bound` stay options; real-world runs decide (*superseded 2026-12-11*: `bbr` is the build's default, `cubic-restart` an option, [`../transport/design.md`](../transport/design.md) §Decided) | 2026-11-11 | [`../transport/transport-conclusions.md`](../transport/transport-conclusions.md) §1 |
| Mobile on lossy wireless; no TCP for the fill unless proven; fill and on-demand latency optimized separately; resilience parked (*superseded 2026-12-20*: keeping the session across a network change is an open question since 2026-12-20, theory from sources and code only, nothing run, [`network-change.md`](../transport/evidence/network-change.md)) | 2026-11-11 | `claude/work-ledger:docs/queue-2026-11-10.md` |
| Telemetry off by default (rate 0); the frame clock kept | 2026-11-11 | the same |
| Telemetry is essential and built now, sampled (*superseded 2026-12-18*: not sampled, one switch, the reader's yes, [`../adr/telemetry-in-production.md`](../adr/telemetry-in-production.md) §7); one implementation per job, so the phone's beacon becomes a switch over the load report | 2026-11-11 | [`what-a-load-report-sends.md`](evidence/what-a-load-report-sends.md) |
| The core design reaches `main`; then two weeks with no merges but those the owner names, one question a branch and a draft PR | 2026-11-11 | [`../lines/release.md`](../lines/release.md) |
| One home per subject, `docs/<subject>/` (this file, the page, `evidence/`), and the product statement's framing | 2026-11-14 | `CLAUDE.md` §Docs; [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §The product |
| Exactness failures are a safety report, not telemetry: always on, never sampled, no pixels or patient data, the load report's endpoint and format; on a mismatch the second decode first, then the frame blocked, the reader told in that frame's view and the report sent at once. The sampled load report alone follows the rate | 2026-11-14 | [`../adr/exactness-in-production.md`](../adr/exactness-in-production.md) §4, §5, §8; [`where-a-frame-can-be-corrupted.md`](evidence/where-a-frame-can-be-corrupted.md) |
| The cache: survey the options before designing further; if OPFS comes out best its design continues, if not the cache gets research of its own | 2026-11-14 | [`cache-options.md`](evidence/cache-options.md); *Open*, below |
| The delivery comparison is theory first, measured as calibration (*Open*, below); transport is another subject | 2026-11-14 | below |
| 10 bits on hardware is the goal, 8 bits the fallback; resources on 10 bits are not cut | 2026-11-14 | `claude/work-ledger:docs/queue-client-2026-11-14.md` amendment 16; `claude/hw10-routes:docs/decode/hardware-10bit.md` (#392) |
| Native is paused: it rides the merges as an experimental crate, off the served path, and no row builds or measures it (*reaffirmed 2026-12-01*: paused, not removed, Amendment 2 of `claude/work-ledger:docs/queue-2026-11-30.md`) | 2026-11-15 | `claude/work-ledger:docs/queue-client-2026-11-14.md` amendment 18; `claude/native-notes:docs/native/README.md` §Status (#396) |
| The web stays the approach; its mobile options are explored before native | 2026-11-15 | `claude/work-ledger:docs/queue-client-2026-11-14.md` amendment 19; `claude/mobile-decode:docs/decode/mobile/README.md` (#397) |
| Only a lost ask is asked again: the session or stream gone, its deadline passed with nothing received, or its own re-dial failed; never a refusal nor a failed check. A lost exact ask waits and is asked again while near (row of 2026-12-04; *corrected 2026-12-05*: it read "a slice already shown exact"); a lost view frame is wanted again 1 s later while the want names it, never withheld (*corrected 2026-12-06*, under review: it read "asked again, once", which blanked every slice owed through an outage longer than the re-dials, [measured](evidence/a-frame-lost-in-an-outage.md)) | 2026-11-16 | `claude/work-ledger:docs/queue-client-2026-11-14.md` amendments 22, 23; `claude/lossless-under-loss:docs/reviews/lossless-under-loss.md` (#378) |
| No second picture for more than 8 bits (the split's fragility, its small decode gain) | 2026-11-16 | `claude/work-ledger:docs/queue-client-2026-11-14.md` amendment 23; `claude/mobile-decode:docs/decode/mobile/new-options.md` §4 |
| The content crop is doubtful (it can cut part of the breast off screen): no build, kept as noted | 2026-11-16 | `claude/work-ledger:docs/queue-client-2026-11-14.md` amendment 23; `claude/mobile-decode:docs/decode/mobile/content-crop.md` |
| Hardware painting first with the check following is acceptable, not ideal | 2026-11-16 | `claude/work-ledger:docs/queue-client-2026-11-14.md` amendment 23 |
| The release is the *evaluation release*, its state *bench-verified* for a stated scope, and `README.md` carries the status line saying which of the seven conditions are not met yet | 2026-11-30 | `claude/work-ledger:docs/queue-2026-11-30.md` Amendment 1; `claude/reviews-2026-11-28:docs/decisions/final-state.md` §2, §5 |
| The view's label is the neutral *AV1 view*; the exact frame's *✓ Lossless* is the one quality claim | 2026-11-30 | `claude/work-ledger:docs/queue-2026-11-30.md` Amendment 1; [`../../client/README.md`](../../client/README.md) §Optimal quality, exact on request |
| Movement is by scroll, not random jumps: a scroll window ahead of the reader, asked nearest first in the scroll's direction, asks already passed dropped, so it shrinks when the scroll outruns the link; no eviction from the cache; latency "the lower the better", 100 ms where a response stops feeling instant, not a target | 2026-11-30 | `claude/work-ledger:docs/queue-2026-11-30.md` Amendment 1 |
| Live metrics on screen for this release: the window filled, frames cached, render and download time (mean), bandwidth, round trip, loss; not built | 2026-11-30 | the same |
| Every comparison of a lossy picture reports PSNR and SSIM beside the noise rule | 2026-11-30 | `claude/work-ledger:docs/queue-2026-11-30.md` §Standing rules |
| One view, the view worker, for phones and desktops: round 2's read (a busy page drops about 6 cine frames in 100 with the page view, none with the worker, on both devices; every other measure a tie, but the phone's first picture and cell W's fill, not decided); the page view removed by commit, its last commit kept in history | 2026-12-01 | `claude/work-ledger:docs/queue-2026-11-30.md` Amendments 2, 4; `claude/phone-run-2:docs/phone-rows/round-2.md`, `raw/2026-12-01/read.txt` there |
| Three deliveries, each selectable from the URL: the AV1 view first with the exact frame on request (the default), the exact series only, and the resolution preview; which one serves best depends on the link and on the series' size against it, and large series are a main use case | 2026-12-01 | `claude/work-ledger:docs/queue-2026-11-30.md` Amendments 2, 3 |
| The resolution preview: an HTJ2K resolution level of the exact frame, shown first where the frame is about two times the screen or more, at the smallest level still at least the screen's size, so paint only scales down; no upscaled level; the rule itself stays evaluated | 2026-12-01 | `claude/work-ledger:docs/queue-2026-11-30.md` Amendments 3, 4 |
| A small series fills whole, a large one uses the scroll window; whether any use needs an ask during a fill is open | 2026-12-01 | `claude/work-ledger:docs/queue-2026-11-30.md` Amendment 3 |
| The WebSocket transport selectable from the URL, off by default; the deploy uses the host network; quinn's 12 000 B initial window stays and `bbr` an option, both later link work (*superseded*: `bbr` the default since 2026-12-11; the WebSocket a fallback after a dial that never reached the server or a silent session since 2026-12-22, [`../transport/design.md`](../transport/design.md) §Decided) | 2026-12-01 | `claude/work-ledger:docs/queue-2026-11-30.md` Amendment 2 |
| 256 MiB of decoded frames a tab stays the line above which a read counts a cost; every memory difference is reported in full beside it | 2026-12-01 | the same |
| One scroll window mechanism, the fill its case where the whole series fits the link's budget, whole groups asked; built behind a URL setting and made the default only if its pre-registered rule finds it better and stable | 2026-12-02 | `claude/work-ledger:docs/queue-2026-11-30.md` Amendment 4; `claude/window-v0:docs/client/evidence/ask-model.md` §12 (design, not built) |
| A slice asked lossless once is shown lossless from then on, for the rest of the series' viewing: no second press, no button back to the view | 2026-12-03 | `claude/work-ledger:docs/queue-2026-11-30.md` Amendment 13; [`../../client/README.md`](../../client/README.md) §Optimal quality, exact on request; [`a-slice-asked-exact.md`](evidence/a-slice-asked-exact.md) |
| A slice asked exact whose exact frame is lost with the connection is a slice not ready, never its view: the last picture stays and it is asked again while near until the frame comes; one exact ask of the viewer's own in flight, the slice under the hand first; a press goes out beside it (*corrected 2026-12-05*: this read "a slice already shown exact", and a press during an outage was failed back to its view after one re-ask) | 2026-12-04, the coordinator on the owner's rule of 2026-12-03; widened 2026-12-05, Amendment 21 | `claude/work-ledger:docs/queue-2026-11-30.md` Amendments 13 and 21; [`../../client/README.md`](../../client/README.md) §Optimal quality, exact on request |
| On a touch screen one finger on the picture scrolls the slices by the distance it moves (8 CSS px a slice, every series), every slice in turn; two fingers pinch and pan; a button turns one finger into window and level | 2026-12-03, the owner | `claude/work-ledger:docs/queue-2026-11-30.md` Amendment 14; [`finger-scroll.md`](evidence/finger-scroll.md) (built, not tried on a phone) |
| An AV1 view's link from the list carries the dial's six fields where the host's certificate is trusted, and the page dials before its metadata lands, checking them, and its port against the transport file, when both land: about one round trip off the open (*measured*, one container, a synthetic 24-frame study) | 2026-12-04, by the cell's rule | [`open-dial-first.md`](evidence/open-dial-first.md) |
| The page preloads the decoder manifest its dial waits for, so it lands beside the first modules: about one round trip off a direct open whose code is not cached, a tie with the code cached (*measured*, one container, a synthetic 24-frame study, a dialling link) | 2026-12-06, by the cell's rule, adopted with no regression | [`manifest-preload.md`](evidence/manifest-preload.md) |
| Once two steps agree, the memory window runs three ahead of the reader for each one behind, kept through a stop and a one-step turn, the held groups first after a one-step turn, a jump asked around the new frame at once (*built*; *measured*: a tie or better on every leg it changes, up to 8 % less wait back over the frames kept and 10–15 % fewer bytes at G 1; one forward leg at G 8, where both builds ask the same frames, past its rule by 0.3 %, decided a tie: both builds ask the same frames there; one DBT volume, one emulated link, software decode). Under windows of 4 to 32 frames *nearby* holds the order's frames at every gesture and sends each frame once, the exact series over a link slower than the steps included; a want held by a re-dial is set before it, in its place among the acks (*measured* 2026-12-24, one 64-frame cine, G 8 and G 1, loopback and one emulated link, headless Chromium; the re-dial in the Node harness only; [`evidence/nearby-small-window.md`](evidence/nearby-small-window.md)) | 2026-12-18, the owner | [`evidence/ask-model.md`](evidence/ask-model.md) §15 |
| On Apple devices the two latest major versions are assumed: iOS and iPadOS 26 and 27 now; 26.0 to 26.3 lack WebTransport and get the WebSocket client unless the link names another (Chromium, not Safari); macOS's reading open | 2026-12-23 | [`../CLIENTS.md`](../CLIENTS.md) §Apple versions the product assumes |
| A fill's next run is issued when the run's last owed frame lands, not its frame `to`: a run's frames land in any order, and a run from a frame in flight sends it twice (*built*, draft PR 774; *the rule*, the fix alone on the trial's downloader, measured on an LTE stand-in: a frame written twice in 0 of 12 visits against 10 of 12, the refill end −143 ms [−220, −100], bytes 1.002× sent for each byte needed against 1.050×) | 2026-12-23 | [`next-run-after-its-frames.md`](evidence/next-run-after-its-frames.md) |
| A dial issues the run wanted during it once, not once for each command that waited on it (*built*, draft PR 822; measured, the downloader driven after an ask, 20 Mbit/s and 60 ms: a frame read twice in 0 of 4 tries against 4 of 4, bytes 1.06× read for each byte needed against 1.29×, the rest frames of a run the reader left) | 2026-12-24 | [`a-run-waiting-on-a-dial.md`](evidence/a-run-waiting-on-a-dial.md) |
| One downloader a page: the exact frame of slice *i* is entry `N + i` of the view's session, read by the server from the exact series' own file that `?exact=` names, ranked under the view's asks and over the fill; the second downloader, its session and the exact transport file's fetch removed (the owner: merged if the final check is fine; *measured*: every reading a tie or better against the release on both emulated links, the step in five steps a visit, one DBT volume, headless Chromium, software decode) | 2026-12-25 | [`exact-frames-as-further-indexes.md`](evidence/exact-frames-as-further-indexes.md) §Brought to the release |

## Known limits

Three edges the release ships with, documented and not fixed (the owner, 2026-12-15; the third 2026-12-18).

* **The painter's edge row.** When the picture's top or bottom edge falls exactly on the centre of a row of screen
  pixels, the graphics chip decides whether that row is in the picture, and OpenGL ES lets each chip decide its own
  way. The chips tried decided against our reference: one extra row under the picture, or its top row missing; columns
  never. The viewer reaches it by itself: a fit whose height has a .5 fraction, the zoom keys, a pan at a
  devicePixelRatio that is not whole (*measured*, SwiftShader in Chromium 141, 16 of 40 edge cells, and two GPUs;
  `claude/work-ledger:docs/queue/PAINT-EDGE-ROW.md`). The fix, a quad a pixel larger trimmed by a scissor, is on
  `claude/paint-edge-row` (PR 506) and `claude/snapped-quad` (PR 508), not merged; `client/paint/paint-worker.js`
  is the parent's on this branch (*derived*, `git diff`).
* **A partial last group not asked ahead.** Under *nearby*, *wider* and *whole series*, with groups of `g` frames,
  when the memory window holds the whole series but not that many whole groups (`b ≥ n` and
  `max(2, ⌊b/g⌋) < ⌈n/g⌉`), the frames of the last, partial group are neither decoded nor kept at frame 0: they are
  fetched only once the reader comes near them, so a step there waits on the link. Run on this branch's
  `wantOrder` and `decodedCount` (*derived*): n 50, g 8, window 50 → frames 48 and 49 not wanted; n 25, g 8,
  window 27 → frame 24; window 56, g 1, or n 9, g 8, window 9 → none. No fixture reaches it, so it is latent, not
  seen. Where and the fix: `claude/dk-simplify:docs/design/dk-simplify.md` §3, candidate 2 (`client/view/controller.js`,
  `decodedCount` and `#keepAhead`'s `budget < n`).
* **On demand's fast scroll.** Under *on demand*, with every frame already kept coded on the device, a scroll faster
  than the decoder: (1) each step sends its own frame as the want, and `#arrived` in `client/view/controller.js` paints
  a frame only while it is still the current one, so a frame decoded after the reader has passed it is never shown, and
  the reader sees the last frame that lands; (2) those late frames are held, since `FrameStore`'s budget is the memory
  window in every preset, until the window is full, scattered along a path the reader may never take again. Run on the
  release's controller in node, 2026-12-18 (*derived*; the five late decodes are chosen, not a measured rate): steps 0
  to 40, frames 3, 9, 17, 26 and 33 decoded late, then 40 → 40 alone painted, all six held. The claim in small is
  `client/view/controller.test.mjs`, *a frame of a replaced want is kept*. Its design: §Open, *On demand past the
  decoder's rate*.

## Open

Each item: the question, what decides it, the evidence so far. The scope of every result cited: cloud runs on three
DBT volumes (`dbts_a1`, `dbts_b1`, `dbts_c1`) of one dataset, no breast ultrasound cine, 4-core hosts without a GPU,
software decode, loopback, a relay or netem, not a radio; phone runs on one phone (Chrome 157), one home link, one
evening ([`phone-run-method.md`](evidence/phone-run-method.md)), and round 2 (2026-12-01: the same phone and one
laptop, home Wi-Fi). The largest fixture is `dbts_b1`, 107 MB exact, while large series are a main use case: no
verdict here reaches a multi-gigabyte series. Transport itself (HTJ2K alone against TCP-based
stacks, WebSocket included) is another subject (the owner, 2026-11-14).

**The memory window by device** (the owner, 2026-12-24). Options: the constant 256 MiB; by device class (`deviceMemory`,
Chrome only); shrinking when hidden, on a failed allocation or on a system warning. *So far:* a page sees no free memory and no
warning in any browser (*sources*); *measured* in one container on `dbts_b_max` (26 MiB frames): the tab is about 430 MiB plus
the window, a cine 130–330 more, and a tab short of memory is killed with nothing seen first (33 of 33); a window past 9 frames
bought only near returns. *Recommended, provisional:* keep the constant, add the report's memory fields, decide the class on
the phone check ([`memory-window-by-device.md`](evidence/memory-window-by-device.md) §6, §7).
In an app shell, the page could take its window's bytes from its host, which reads the device: Android and the desktops, not
iOS (*theory*, [`../native/evidence/memory-that-follows-the-device.md`](../native/evidence/memory-that-follows-the-device.md) §4).

**Which delivery, on which link and series.** *Decided 2026-12-01* (§Decided): three deliveries, each selectable
from the URL, the AV1 view first the default. *Open:* where each wins. *Theory*, nothing run
(`claude/link-profiles-map:docs/transport/link-profiles.md` §5–§7, 2026-12-02): on the round's phone with `dbts_b1`
the view is decode-bound from about 77 Mbit/s, the resolution preview beats it from about 97 and the exact series
from about 357 (all derived, one phone's decode); a series' size moves no crossover, it decides whether a whole fill
fits the time; eight predictions pre-registered there. *Measured once* (`claude/fit-switch`, no PR yet; one 4-core
host, software GPU, a relay, three DBT volumes): on `dbts_b1` the resolution preview's first picture took 0.59 of
the view's on a clean link and 0.92 on an LTE profile, its fill, ending exact, 1.58 and 5.18 times the view's
lossy fill; PSNR 46.1 dB, SSIM 0.990, e_N/σ 2.67 at the phone's screen. Why the view fills `dbts_b1` in 3.68 s on
the phone against the exact series' 1.74 s: the decode, its three decoders busy 83 % of the fill (measured,
`claude/view-fill-phone:docs/decode/README.md` §The view's fill on a phone, diagnosed). *Decides:* the
resolution preview against the AV1 view at the target screen on the same metrics, then the profiles' predictions on
real links. The earlier framing, kept for its arms: arm A the optimal-quality view only; B HTJ2K lossless only; C1 the approach (the
optimal-quality fill, then an exact frame on request: an on-demand latency); C2 the fill, then the whole exact series,
measured, not summed. *Theory:* fill ≈ max(bytes × 8 ÷ bandwidth, frames × decode per frame ÷ decoders) + rest; the
view's bytes are a fraction of the exact series' ([`optimal-quality-bytes.md`](evidence/optimal-quality-bytes.md)),
so A and C1 win where the link binds and lose the margin where decode binds. *Decides:* per load, wire time, decode
floor, rest, the decoder route taken and bytes; phone CPU per process; server egress and CPU; rendering fixed, arms
interleaved; the calibrated home Wi-Fi ([`which-links-a-phone-meets.md`](evidence/which-links-a-phone-meets.md)), then
a sweep toward cellular and congested Wi-Fi with random loss, each profile labelled measured or assumed, then the
phone where an arm's regime changes; one table per profile, in the repository. *So far:* none run; no protocol.
The profiles and each arm's regime on them, from sources: [`../transport/link-profiles.md`](../transport/link-profiles.md)
(2026-11-14).

**Whether a stall reads the stack's round trip.** A stall is called by waiting out silence, `getStats()` having been taken as
absent from Chrome ([`../adr/client-window-depth.md`](../adr/client-window-depth.md)); [`engines.md`](../decode/engines.md) §Measured, row 3, records it present on Chromium 160.0.8173.0, a
pre-release build (`smoothedRtt`, `minRtt`, `rttVariation`, `estimatedSendRate`), and on Firefox. *Options:* silence
alone; the stack's RTT where `getStats()` resolves, silence elsewhere. *Theory:* the RTT shortens the wait before a
stall is called on a link whose round trip is known. *Decides:* a stable Chromium's `getStats()`, then a stall timed
both ways. *So far:* nothing run.

**The copy out of the browser's decoder, on a phone.** The native pack is decided on a cloud host (row in *Decided*); whether it
gains as much on a phone's memory bandwidth and collector is open. *Decides:* the phone's cell,
[`copying-a-frame-out-of-the-decoder.md`](evidence/copying-a-frame-out-of-the-decoder.md) §4, one command.

**Where the cache keeps frames.** OPFS, IndexedDB, Cache Storage, Storage Buckets or memory only; decoded samples (no
decode on reopen) or coded bytes (a decode on every reopen, which the 2026-10-10 rule excludes). *Leaning*, theory
only ([`cache-options.md`](evidence/cache-options.md)): OPFS as built, decoded samples. *Corrected 2026-12-23:* the
2026-10-10 rule was lifted 2026-11-30 and coded bytes in OPFS decided and built 2026-12-01 (§Decided, this page); what
stays open is decoded frames per device. *Decides:* a phone's cold read
and check of one decoded frame, measured against its decode. *So far:* no cache writer arm passed on either engine
([`cache-io-thread.md`](evidence/cache-io-thread.md)); the ring of slots qualifies on both under the amended bar, its
build waiting for review ([`frame-memory-ownership.md`](evidence/frame-memory-ownership.md)); per-engine limits in
[`cache-in-opfs.md`](evidence/cache-in-opfs.md). The empirical choice between OPFS sync, OPFS async, IndexedDB
and Cache Storage (`claude/cache-plan:docs/client/evidence/cache-plan.md`): four lab arms built and reviewed through a
third fix round (the owner's yes, 2026-11-16), run 2026-11-18/19 and judged (§9, §10 there): no arm passes on either
engine; OPFS sync and async pass every read, reopen and write-rate cell (async not Firefox's reopen at 512²), held back
by a PSS bar at 512² the rig cannot resolve; one more interleaved run owed (§10.4). *Answered for this release, 2026-12-01*
(the decided row above): coded bytes in OPFS, in the downloader; decoded frames stay open per device
([`cache-plan.md`](evidence/cache-plan.md) §11.7).

**What the cache leaves on a device.** Bare pixels, protected only by the device's disk encryption; a default per
device kind, or a policy the deployment sets? ([`what-the-cache-leaves-on-a-device.md`](evidence/what-the-cache-leaves-on-a-device.md)). The owner's.
*Assumed 2026-11-30*, not designed: what a persistent store leaves is removed by us or another process, no residue
(the week's standing rules, `claude/work-ledger:docs/queue-2026-11-30.md`).

**What bounds a fill on the phone.** *So far:* the decode, every one a software request (the product asks WebCodecs
for `prefer-software`); the decoder count not varied, so the phone's saturation is not shown
([`fill-bound-on-phone.md`](evidence/fill-bound-on-phone.md); the cloud's decode cost:
[`decode-speed-of-the-optimal-quality-picture.md`](evidence/decode-speed-of-the-optimal-quality-picture.md)).
*Decides:* a phone round recording the route and per-frame arrivals, the decoder count varied; the decode protocol
at `cores` 1 and 2.

**Decode on a phone, and hardware.** *So far (2026-11-15):* full precision today only off hardware; a hardware frame
is checked only at 8 bits, by inverting the engine's conversion; leaning, AV1 in software until the phone cells report
(`claude/mobile-decode:docs/decode/mobile/README.md`, #397). No shipped browser route serves the checked 10-bit view
(`claude/hw10-routes:docs/decode/hardware-10bit.md`, #392 §Review). By the sources (2026-11-14), no browser hardware path returns the
view's samples on the phone ([`../decode/hardware.md`](../decode/hardware.md) §11, §16; its device probe, §17). The 8-bit view costs 1.14–1.86× today's bytes at
its highest Q under the noise rule's bar, on 19 DBT volumes (`claude/depth8:docs/av1/depth-cut-8.md`, #389). The
checked 8-bit hardware view in studio range (16 to 235, 220 levels, against the series' own depth) may be explored
further (the owner, 2026-11-16; `claude/mobile-decode:docs/decode/mobile/hw-inverted.md`). *Decides:* the probe and
the decode cells of the next round (`claude/phone-protocol:docs/phone-rows/next-round.md`).

**The resolution preview's rule.** *Decided 2026-12-01* as a delivery (§Decided): a level no smaller than the
screen, used from about two times the screen. *Open:* whether that threshold is the best one ("It might not be the
best approach, even if we end up choosing it for this urgent demo", the owner, 2026-12-02); a multi-gigabyte series'
preview of the whole, and a level stretched on a large screen, not built ("will add complexity that we don't want for
now"). *Earlier (2026-11-17):* a level judged at display scale, not at the screen's size, failed the visually
lossless proxy (`claude/mobile-decode:docs/decode/mobile/htj2k-preview.md`, #397). *Decides:* the comparison above,
then the owner.

**What round 2 left open.** *Decided 2026-12-01* (§Decided): the view worker, for both devices. Two findings
stay open: the first picture was counted from the navigation, which after a relaunch includes the runner's wait (the
phone's page median read 10.5 s; counted as round 1 did, a tie); and the memory cell ran worker loads first on each
renderer, so its −2.1 to −3.9 GB for the worker can miss a worker cost, the phone 9.3 GB into swap
(`claude/phone-run-2:docs/phone-rows/round-2.md`). Earlier evidence: [`view-target.md`](evidence/view-target.md),
[`view-worker-under-a-busy-page.md`](evidence/view-worker-under-a-busy-page.md),
[`view-worker-start.md`](evidence/view-worker-start.md).

**Two failures from the phone run.** A failed Lossless is not asked again (#378,
[`lossless-after-a-failed-ask.md`](evidence/lossless-after-a-failed-ask.md)); a hidden page loses its AV1 decoder
mid-group (#376, #377, [`hidden-page-decode.md`](evidence/hidden-page-decode.md)). *Decides:* each review, then the
next phone round. *So far:* #378 asks again only a lost ask (decided 2026-11-16, above), reviewed with no
blocker (`claude/lossless-under-loss:docs/reviews/lossless-under-loss.md`), built in the release on 2026-12-02 for the
exact ask (`Controller.showExact`; the view's frames since PR 452); whether one re-ask is enough, the owner's.

**Exactness after a mismatch.** (*Corrected 2026-12-23*: built 2026-12-05, the frame blocked, never painted, §Rules; the
sentence after this predates it.) The 2026-11-14 decision is not built: the tip marks and paints, and the load report
sends nothing at rate 0 ([`what-a-load-report-sends.md`](evidence/what-a-load-report-sends.md)). For the owner: a
coded-bytes digest, to tell the bytes' fault from the decoder's
([`where-a-frame-can-be-corrupted.md`](evidence/where-a-frame-can-be-corrupted.md) Q1); a series without digests;
whether a blocked frame has a reveal; each worked from a fault model, 2026-11-22
([`integrity-model.md`](evidence/integrity-model.md) §6, §7, theory). How the load and safety reports leave the page is chosen empirically between `sendBeacon`,
`fetch` with `keepalive` and the WebTransport session, and two receivers; run 2026-11-16 to 18 and judged
(Chromium cell D only, provisional): BEACON and KEEPALIVE pass, the hybrid timing leading at-hide by 50 points; the
carrier, the safety report's carrier and the receiver undecided ([`evidence/report-plan.md`](evidence/report-plan.md)
§Verdict review; the rig #395). Telemetry stays off (*corrected 2026-12-23*: a visit report is sent on the reader's yes since
2026-12-03, its one switch since 2026-12-18, [`../adr/telemetry-in-production.md`](../adr/telemetry-in-production.md) §7, §8).

**The optimal-quality frame checked as coded** (#368): every frame, the shown one and the rest at a rate, or not
taken. *Decides:* its six review findings fixed, a phone row, then the owner
([`optimal-quality-reconstruction-digest.md`](evidence/optimal-quality-reconstruction-digest.md)).

**What the label may claim.** No quality word on the view: *AV1 view*, a neutral name (2026-11-30), until a reader test; an automatic exact request at narrow
windows, and whether the interpreting role gets the exact frame without asking, are options
([`which-quality-is-visually-lossless.md`](evidence/which-quality-is-visually-lossless.md),
[`rules-for-showing-lossy-pictures.md`](evidence/rules-for-showing-lossy-pictures.md)). So is the exact frame sooner:
by strips, or an exact level picture first, and in what words
([`exact-frame-by-htj2k-layout.md`](evidence/exact-frame-by-htj2k-layout.md),
[`htj2k-progressive-delivery.md`](evidence/htj2k-progressive-delivery.md)). The owner's.

**What a view asks for.** Never designed (the owner, 2026-11-02). Proposed, theory only: one rule, a memory window
from the current frame; several series under a client arbiter ([`what-a-view-asks-for.md`](evidence/what-a-view-asks-for.md),
its §5 decides; [`how-viewers-and-readers-ask.md`](evidence/how-viewers-and-readers-ask.md)). *2026-11-22, theory:*
a model of the reader gives one key, a frame's need time, for the want, the store and what the transport commits;
with no slice skipped its hold lets go behind first while the reader moves and stays centred while the reader
dwells (the window behind first derived was struck by its fix), and it takes `waitAhead`'s k (removed 2026-12-01, below) as the frames committed
([`ask-model.md`](evidence/ask-model.md); its §7 lists what a cloud run could refute, its §9 the owner's calls). *2026-12-02, design:* window v0, the decoded window and the bytes kept ahead of it on one
order, the fill its case ([`ask-model.md`](evidence/ask-model.md) §12; not built). Beside it, each the
owner's: an ask during a fill ([`ask-during-a-fill.md`](evidence/ask-during-a-fill.md)), a scroll ahead
([`what-a-scroll-ahead-asks.md`](evidence/what-a-scroll-ahead-asks.md)), an ask behind the decoders
([`ask-behind-a-decoder-queue.md`](evidence/ask-behind-a-decoder-queue.md)).

**The default's keep depth** (the owner, 2026-12-22: is K = 0 the best default). Options: K = 0 (*nearby*), seconds of
link (*wider*, 10 s; 2 s), frames or MB, the rest under a size, K only one way. *Theory:* K moves nothing where the series
fits its memory window; on several GB, seconds of link are a few frames. *Decides:* a K that removes a wait of 100 ms or
more and costs no jump over 50 ms. *Evidence (measured, one series and link, 2026-12-22):* every K removes 0.35 to 1.3 s on
a scroll, a silence and a return, and costs a far jump while it keeps about 80 ms; K only one way (2 s, after two steps the
same way) removes 0.8 s on a scroll at no cost to either jump under `cubic-restart`, so it is proposed to the owner as
the default, its MB beside it, scoped to that controller (T1); under `bbr` K = 0 stands
([`keep-ahead-depth.md`](evidence/keep-ahead-depth.md) §8, §9.2.1).

**On demand past the decoder's rate** (§Known limits; the owner, 2026-12-18: documented now, designed later). Options,
each *theory*, nothing run: (a) a late frame painted when it is nearer the reader's position than the one shown, so a
fast scroll shows more of its path, at a paint each; (b) the frames passed let go at once, so on demand holds about one
frame and no scattered ones, and a step back decodes again; (c) the frames around the reader decoded from the device's
kept copies, with no network use (the owner's idea, the first candidate), so a scroll near the reader waits on no
decode, at the memory and decoder work *nearby* spends, without its link use. *Decides:* a timed scroll over kept
frames at several speeds: each step's wait and the frames painted against the steps. *Evidence:* (c) built and measured on the viewer 2026-12-22, PR 702, parked until *on demand* is a goal ([`../adr/on-demand-waits-for-a-goal.md`](../adr/on-demand-waits-for-a-goal.md); *corrected 2026-12-23*: this read "none yet").

**Safari holds the view worker after a paint.** On two macOS runner images (virtual GPUs), Safari 27.2's view worker
runs nothing for about 15 s after a context's first or second paint, inside no call, and Safari drops the WebGL2
context within 0.6 s of its running again; the asks wait behind it. Its cause, read in Safari's source and caught in its
stacks: WebKit's read of a WebGL canvas (the transferred canvas's commit, or `drawImage`) waits on a flush the GPU
process, idle, never answers, until WebKit kills that process as unresponsive (*measured*, 8 of 8, §15; the 15 s is
the source's timeout, *theory*, §14). The painter repaints once the context is restored, and the restored context holds again at its next
paint (*measured*, 4 of 4). A kept drawing buffer does not free it; an `ImageBitmap` hand-off to a `bitmaprenderer`
canvas did, on the stand-in, whether the page shows it (6 of 6) or the worker puts it on the transferred canvas (4 of 4;
[`where-safari-holds-the-asks.md`](evidence/where-safari-holds-the-asks.md) §8–§17). The release at `b0faea90a` does the same in Safari 27.2 on both images, over both transports: every frame
exact, a wait of about 15 s at the second step, at a jump and at most returns (*measured*,
[`safari-draws-the-release.md`](evidence/safari-draws-the-release.md) §4). **The bitmap hand-off built** (draft PR 796): in
WebKit alone, the paint module draws on a WebGL2 canvas of its own and hands each paint to the transferred canvas as an
`ImageBitmap`; with it the release never held in Safari, every check exact as read (the drawing buffer; Safari's screen
is not readable), no wait over 10 s (a later run's seventh step waits 4.03–4.08 s in each of 12 `macos-15` rounds, none on
`macos-26`: the 8th frame held by T9's WebTransport stall until the 3 s stall guard finishes on the WebSocket, not the paint;
[`safari-paint-three-ways.md`](evidence/safari-paint-three-ways.md) §5, §10) where 28–31 of 72 points
waited 13–17 s, no context lost (*measured*, three runs; for every browser it cost Chrome about 2 ms a step and 3 ms a cine
paint, resolved at the level of whole rounds, so it is WebKit's alone by its pre-registered bound;
[`bitmap-hand-off.md`](evidence/bitmap-hand-off.md) §5–§8). *Open:* whether a real Apple GPU holds (its GPU process is
idle, not slow: more plausible, not shown); one path or two, and whether the restore, unreached since, stays.
*Decides:* the owner's merge of PR 796, form A or B; the owner's steps on a Mac or iPhone say whether readers are hit.
**MDN's "synchronous display" beside it** (draft PR 1071, `?paint=page-bitmap`): in Safari 27.2 on these runners each bitmap the view
worker posts reaches the page as `null`, so the page shows nothing, though its worker is not held; in Chrome it is exact, and alone of
the three it shows nothing while the page's thread is held (*measured*, run 52155497485, repeated;
[`safari-paint-three-ways.md`](evidence/safari-paint-three-ways.md) §5–§6, §9). Every way to a placeholder, 796's included, makes a call that waits
on the GPU process each frame, and so does the post (*theory*, §2 there). The `null` is Safari's: no bitmap a worker posts, 2D's
included, arrives there (*measured*, run 52166291258, §9 there), so this way is out in Safari on these runners.

**The view worker's open table**, seven questions, each with what decides it
([`view-worker-design.md`](evidence/view-worker-design.md) §Target; the cine clock:
[`frame-clock-in-a-worker.md`](evidence/frame-clock-in-a-worker.md); the downloader merged into it:
[`receive-loop-beside-paint.md`](evidence/receive-loop-beside-paint.md)). Proposed: keep the start's fix and remove
`viewWorkerAfterDownloader`.

**Transferred pixels** ([`transferred-buffer-per-frame.md`](evidence/transferred-buffer-per-frame.md)): *answered
2026-12-03*, merged with the release of that date: transferred frames are the default and `pixels: "shared"` the lab's
old arm ([`navigation-memory.md`](evidence/navigation-memory.md) §7). Whether that arm goes (C9 of
`claude/paths-inventory:docs/paths-inventory.md`): a phone run, pre-registered, not run
([`exact-decode-and-frame-memory-on-a-phone.md`](evidence/exact-decode-and-frame-memory-on-a-phone.md) §1 Q2).

**Settings removed 2026-12-01** (the owner's yes to `simplify-fable.md` §6.5 lines 4–6, Amendment 2 of the week's
queue; the last commit holding each is `014822c5e`, and the lab's levers refuse their names): the ask-order settings
`waitAhead` ([`ask-order-during-fill.md`](evidence/ask-order-during-fill.md)), `span` and `holdEveryOther`
([`spanning-small-gaps-in-the-misses.md`](evidence/spanning-small-gaps-in-the-misses.md)), which the scroll window
replaces; the downloader's `refill` modes other than the head re-ask, `openingAsk: false` and `wireBuffers`, each a
closed measurement; and the AV1 decode's paths nothing reaches: the WebCodecs try of an optimal-quality frame over
10 bits (an optimal-quality series is ≤ 10 bits by the owner's rule), the mixed decode (`mixed`, `av1-mixed`) and a
scalable unit's base as a preview (`onPreview`). A frame over 10 bits goes to dav1d alone, its depth named as the
refusal. Kept against the audit: `refuseWebCodecs`, the demo check's lever for the dav1d fallback (`README.md` §Demo).

**Contradictions for the owner**, none settled by a later decision; listed, not resolved:

1. The accepted stride ADR skips slices at 9 slices/s, a rate no source gives, against a measured 25–30 slices/s and
   IHE's "shall not skip slices" for DBT ([`scroll-rate-and-skipping.md`](evidence/scroll-rate-and-skipping.md)); the
   cine that never skips is on a branch, not here ([`cine-shows-every-slice.md`](evidence/cine-shows-every-slice.md)).
2. [`frame-memory-ownership.md`](evidence/frame-memory-ownership.md)'s questions 3 and 4 print as answered what a
   later branch records as proposed.
3. The phone run's 10-minute rule stopped its Wi-Fi block after four of six octets: does the rule stand against a
   six-octet reading, and do the run's two `bbr` failures withdraw `bbr`? ([`view-target.md`](evidence/view-target.md),
   [`congestion-controller.md`](evidence/congestion-controller.md)).
4. *Moved to Decided 2026-12-25:* `readMin` removed.
5. The visually-lossless bar, 1.00 or 1.03 of the noise, and whether denoising counts (the owner's questions of
   2026-11-10; [`which-quality-is-visually-lossless.md`](evidence/which-quality-is-visually-lossless.md)).
6. The ring's Firefox result was run on Firefox 155, not the 159 its bar was set on
   ([`frame-memory-ownership.md`](evidence/frame-memory-ownership.md)).

**Elsewhere:** the viewer's code fetched while the list is read: about three round trips off a first visit's click, a tie on a second, 0.4 MB a list visit on an empty cache (*measured*, one synthetic study, not merged; [`list-preload.md`](evidence/list-preload.md)); native's open items ([`../lines/native.md`](../lines/native.md); its evidence is `evidence/native-*.md`); dav1d fetched only when WebCodecs refuses, built and all three rules met on the product's viewer, −253 to −263 ms to the first picture accepted, none lost refused; the series list still warms dav1d (*measured* 2026-12-22, one cloud host, two DBT volumes, views opened cold; in review, not merged; [`dav1d-fetched-on-need.md`](evidence/dav1d-fetched-on-need.md),
[`av1-cold-open-depth-hint.md`](evidence/av1-cold-open-depth-hint.md)); a wake before the exact ask
([`wake-before-lossless.md`](evidence/wake-before-lossless.md)); the WebGL painter on a real GPU; Firefox and WebKit
([`browser-av1-profile-support.md`](evidence/browser-av1-profile-support.md),
[`browser-decode-routes.md`](evidence/browser-decode-routes.md); each result per engine: [`../decode/engines.md`](../decode/engines.md)); `sf.jxl` and G > 1 for AV1 cine from the PCS
contract ([`../lines/codecs.md`](../lines/codecs.md)); the reviews' and proposals' open items in
[`../lines/client.md`](../lines/client.md).

**A return to a seen frame under *nearby*.** The old run's frames, landing outside the want, decode beside the return's
own and double its decode on three cores (*measured*, [`return-seen-wait.md`](evidence/return-seen-wait.md) §4). A
change that holds them back while the want decodes is **proposed** (2026-12-22, a pre-registered rank test, §11 to §12
there): F's returns faster than today's (P 0.64, p 0.017) with no cost on the jump or the scroll cells, on one series,
one link and a 4-core container; its gain on a phone is not measured.

**What series that are not cine-like get.** Not stated yet. *So far (2026-11-22), theory and sources only*
([`non-cine-series.md`](evidence/non-cine-series.md)): three classes, not one. A large single frame at 12 bits or
under (the synthesized 2D picture of each DBT view, a 2D mammogram) is half the pictures of a DBT exam: proposed, its
exact frame alone, whole, and no AV1 view; an exact level picture first is measured at level 2 (`ffdm_d`), and level 1,
the level a phone's device pixels need, is the one cell worth a cloud run. Ultrasound
stills are a stack of exact frames once the ingest admits a real series (mixed sizes, a clip among stills, a lossy
source: refused today). Over 12 bits waits with tiles (2026-10-10). A frame larger than the device's largest texture
is refused by name, the canvas cleared (*corrected 2026-12-01*: it painted nothing and said nothing;
[`../../client/paint/README.md`](../../client/paint/README.md) §The contract). *Decides:* the `non-cine-series` page, then the owner.

**Whether the deploy keeps the cross-origin isolation headers.** Nothing the product runs needs isolation (2026-12-22,
read, not run: [`isolation-need.md`](evidence/isolation-need.md)); the lab's `wait` clock and `pixels: "shared"` do.
Keeping them costs a viewer framed by, or opened from, another origin's page (derived from the browsers' rules) and buys
the product nothing. *Decides:* the owner.

**One name per concept in the page's start messages.** *transport* names the transport file's URL, its contents and
the client's module; `levels` reaches the decoder apart from `groupLength`; *decode* is D in the view's start and
"deliver coded" in the downloader's. Options per item: rename, leave. *Proposed 2026-12-22, read, nothing built:* the
URL one name and `levels` once, about 17 lines, nothing a deployment sees; the rest optional or left
([`transport-and-decode-names.md`](evidence/transport-and-decode-names.md)). *Decides:* the owner's review.
