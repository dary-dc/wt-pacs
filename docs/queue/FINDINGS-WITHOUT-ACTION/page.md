# Findings without action (2026-12-22)

By FINDINGS-WITHOUT-ACTION (`docs/queue-measure-2026-12-22.md`). **Read, not run**: nothing here was built, timed or measured.
Swept: `docs/` at `claude/release-v0` `822bfd511`, the studies on `claude/release-gather-studies` `55da266aa`, and the Result
sections (2026-11 and 2026-12) and row pages of `docs/queue/` on `claude/work-ledger` `bfd8d9a2c`. Every "still holds" below
was read in the code at `822bfd511`; a line number is that commit's. Each number keeps the fixtures of its source, named with it.

Kept: a **measured or sourced** finding that the product (`server/`, `client/`, `common/`) loses time, bytes, CPU, memory or a
frame, with no fix in the code, no row in any queue file and no decision against. Excluded as already rowed: the sender's
excess (SENT-BYTES, SENT-BYTES-FIX), DEFECT-HUNT's minors (MINOR-DEFECTS-FIX), the removals, the controller default
(PHONE-CONTROLLER-CELL), the short-transfer gap, a jump's stale frames (JUMP-WAIT), the five WASTE areas' general hunts
(a finding below that sits in one is named so that row cites it, not redoes it).

## The owner's example

*quinn's pacer leaves any BBR window-limited* (`docs/transport/transport-conclusions.md:499`, sourced from quinn 0.11.18
`connection/pacing.rs`): **has a decision against** — the same page, "Not proposed again: … a pacer patch alone" (`:3036`), a
prototype pacing at BBR's own rate overflowed as much (`:222-224`); and SENT-BYTES's plan varies the send window and pacing
one at a time. Nothing to add. Its spurious-loss evidence (120–460 a visit at the slow-start exit; ~140 under reordering,
`transport-conclusions.md:2122`, `:1495`) is not named in SENT-BYTES's brief: passed to that row here.

## Fix rows appended (ranked by what a reader gains)

| # | finding | source, verbatim | kind | still holds | row |
| --- | --- | --- | --- | --- | --- |
| 1 | At a reading pace a dead path is noticed at Chromium's close, 6.45 s after the cut, not at the 3 s stall; and the stall's wait doubles at each re-dial and never returns to 3 s in a page | `docs/transport/evidence/connection-migration.md:202-205`: "each ask stamps `issuedAt` … so a reader asking every 250 ms keeps the silence under 3 s. Both arms re-dialled at Chromium's own close, 6.45 s after the cut, not at 3 s … Not fixed here"; WEBSOCKET-FALLBACK-DESIGN-REVIEW findings: reset "only in `start()`" | measured (loopback, headless Chromium, 6 of 6 cuts); the doubling never reset: a code-read defect kept by the code, its cost measured at `ARCHITECTURE.md:1753`, `:1757-1760` (*corrected, m3*: first "from the code") | `client/transport/downloader.js` `ask()` :499 and `issueFill()` :588 stamp `issuedAt`; `watch()` :599-601 `quietMs *= 2`; reset only :787 | STALL-FROM-OLDEST-ASK |
| 2 | *Lossless* pressed while the view downloads waits behind the view's bytes; the owner chose the pause (Amendment 12), built once in the lab, never in the product | EXACT-BEHIND-FILL Result: "1.3-1.7 s extra on slow test links, up to five times the minimum under read-ahead … built once in the lab and saved 2.3 s on the slowest link, but never reached the product" | measured (relay forms LOSS, DEEP18, LTE, CLEAN, one 4-vCPU container, headless Chromium; the 2.3 s on the 12-03 release) | the view's downloader knows nothing of an exact ask (`downloader.js`; `viewer.js` `connectExact`); only STREAM-STOP-BUILD's server half is in | EXACT-PAUSES-FILL |
| 3 | A decoder replaced mid-group fails the rest of its group for the session | `docs/reviews/hidden-page-decode.md:71`: "Not fixed, proposed: a decoder replaced mid-group, for a real loss, could have its group asked again from the keyframe on the new decoder instead of failing the rest"; `docs/phone-rows/README.md:128`: "does not recover the groups it was decoding" | measured (one Android phone, load `2ed36cb0`: 29 of 50 frames) | `downloader.js` `replace` :686 → `again`; `decoderFor` :146 gives a non-key frame only to the decoder whose `next` it is; `orphaned` :158 fails it; `controller.js` `refused` withholds it; `aCrashIsRecovered` covers only one-frame groups | REPLACED-DECODER-GROUP |
| 4 | Every AV1 page fetches dav1d's WASM even when WebCodecs decodes every frame | `docs/client/evidence/dav1d-fetched-on-need.md:43-47`: "(a) and (a′) ask three times (636 484 B raw, 243 779 B gzipped). First picture pooled against (a): … **(c) −128.5 ms**"; refused route "(c) −128 ms, 0 of 12 over: holds" | measured (2026-11-12, one 4-core cloud host, headless Chromium, three DBT volumes, dav1d over TCP); `docs/lines/proposals.md:48` "None queued" | `client/viewer/head.js:44-55` preloads it; `client/decode/av1.js:18-20` `init` fetches it in each decoder | DAV1D-ON-NEED |
| 5 | The HTJ2K decoder is built with emscripten 3.1.74; 6.0.x decodes the projections faster | `docs/decode/README.md:3264-3266`: "better and confirmed on the projections, ×0.850 at 1× and ×0.903–0.929 at 4×"; `docs/codecs/README.md:163` "a recipe fix owed (6.0.2 dropped `wasmBinary`)" | measured (one 4-core cloud host, n 12–24, A/A rule; six cells not conclusive at A/A sd 2.4–11 %) | `client/decode/wasm/build/pins.sh:5` `EMSCRIPTEN_VERSION=3.1.74` | DECODER-REPIN |
| 6 | A page opened from the series list keeps its downloader worker when the connect fails | IDLE-WORKER-FIX Result: "a page opened from the list dials inside `view.connect` … a failed connect still leaves it running" | a code-read defect kept by the code, not measured (*corrected, m3*: first "derived from the code", under a page that keeps only measured or sourced findings) | `client/viewer/viewer.js:353` (`dialled` undefined on that path); `view.js:77` keeps it in `#downloaders`; only `#end` ends it | LIST-CONNECT-WORKER |

Theory, for the gain: (1) about 3.4 s sooner re-dial at a reading pace (derived from the measured 6.45 s against the 3 s
stall), and 3 s instead of 6, 12, 24 s for each later dead path in a page; (2) 1.3–1.7 s sooner to the lossless picture on the
relay's slow forms; (3) up to G − 1 slices (7 at G = 8) viewable instead of withheld per lost decoder; (4) ~128 ms to the
first picture and 0.24–0.64 MB per AV1 open on the cloud host, nil on a device whose WebCodecs refuses AV1; (5) 7–15 % less
decode time a large frame on the cloud host, where on a phone the decode binds the AV1 fill (`docs/client/design.md:179-180`,
one phone); (6) one worker less on a page already failed. Rows 1, 2 and 3 touch `downloader.js`, as JUMP-WAIT and
MINOR-DEFECTS-FIX do: each from `claude/release-v0`, merged one at a time.

## The rest: one line each, with what decides it

* **Initial RTT 100 ms** (`transport-conclusions.md:1878-1883`, measured: +699–701 ms on an open whose first flight is lost, 0.8 % of
  opens at 1 % loss; `tuning.rs:96` `initial_rtt_ms: None`): a default change, draft #41 (`7b4519c5`); decides: **the owner's yes**, with its probe bytes (1.9–6.6 KB on slow links).
  *Corrected (m1)*: PR 41 is closed, unmerged since 2026-11-18 (head `3054d01b`); `7b4519c5` still exists, so the owner's yes needs a new PR. The same
  "draft #41" at `transport-conclusions.md:1940` is corrected on `claude/findings-docs-fix` (PR 635).
* **PGO in the image** (`merge-readiness.md:350-352`, measured −13 % server CPU a MB, A/A ±1 %; `deploy/Containerfile:45` plain build): "Putting it in the image is the owner's call. Not a build row"; decides: **the owner's yes**. Server CPU only.
* **Wake the radio before *Lossless*** (`docs/client/evidence/wake-before-lossless.md:48-52`, −103 and −105 ms on the relay's radio model only): decides: its pre-registered phone run on cellular (20 dwells an arm, adopt at ≥ 30 ms).
* **Decoder count on the phone, and decoders started before they are needed** (`docs/client/design.md:179-180`, measured on one phone: "its three decoders busy 83 %"; `docs/decode/README.md` §Not yet tried row 5, "one decoder in 9 of 12 cells"; `downloader.js:26` `min(3, cores)`): decides: a phone round varying the count, and a start-on-need run (the owner's trade: decode-bound fills ×1.02). Cited for WASTE-DECODE.
* **One copy out of the WASM heap, RGB packed in a second pass** (`docs/decode/README.md:3277-3288`, measured Chromium ×0.81–0.93, −26 MB on `ffdm_d`; `htj2k.js:57,72`): decides: Firefox's grey cells on a host with A/A under 2 %, or the owner adopting it per engine. Cited for WASTE-DECODE.
* **Two GPU textures made and deleted each new frame** (HW-COST-SPLIT-FIX, derived; `client/paint/paint-worker.js:111,115`): cost never measured; decides: one GPU cell. Passed to WASTE-DECODE.
* **A revisit decodes again, up to G decodes** (`docs/reviews/pr-450.md:98-100`, decode times measured, revisit derived): decides: the D5 table run, then the owner's Q4 (decoded frames kept per device).
* **No `navigator.storage.persist()`** (`docs/reviews/pr-450.md:93-96`, sourced; no call in `client/`): the owner's open choice 5 (`frame-memory-ownership.md:708`).
* **Resume a cut frame by offset** (FILL-CUT-COST Result, measured on the relay: 0.10–0.55 s a cut on 262 kB and 1 MB frames): decides: the owner's word on a design (wire, server, client).
* **Frame 0 behind every frame's first packet under Cubic** (studies `short-transfers-against-http3.md:172-178`: 511 ms against 245, measured; cause theory; `link.rs:131-134` opens before it ranks): decides: a net-log of the order on today's build; under the default `bbr` the gap was 168 ms.
* **A refused series re-dialled five times, the reader told "session lost"** (`docs/ingest/pacs-receive-design.md:573-575`, measured 2026-10-26; `downloader.js` `resume()` `tries: 5`): decides: the owner scheduling the close-code capsule (D10), or a client rule for a close before any frame.
* **A dead exact session found at the ask, 15 s late** (`lossless-after-a-failed-ask.md:67`, derived; `tuning.rs:93` keep-alive off): decides: the owner on ADR `transport-idle-sessions.md` (proposed), and one dead-path run; Chromium's own 15 s ping may cover it.
* **The transport's lookup on the dial** (`docs/ARCHITECTURE.md:1467-1474`, measured +1.00 round trip 7/7, stub resolver one RTT away; no `dns-prefetch`): decides: one interleaved open with the hint; WASTE-OPEN cites it.
* **Old client code after a deploy** (CODE-FRESH, sourced; `deploy/nginx/wt-pacs.conf.template:6-9`): the owner dropped CODE-FRESH 12-15 (`docs/lines/coordination.md:308`); decided, listed only because `docs/lines/client.md:103` still says it waits.
  *Action (m2)*: that line corrected in place on `claude/findings-docs-fix` (PR 635, into `claude/release-v0`).
* **Firefox dispatch failing 17 of 781** (`docs/decode/engines.md:30`): predates the group-routing fix of 2026-12-01; decides: one `run_firefox.sh dispatch`.
* **Docs that say a fixed thing is open**: `docs/lines/release.md:100` (one re-ask withholds every wanted frame: `controller.js:465` now re-wants); the hidden-page evidence (frozen decoder: fixed, `downloader.js` `frozenMs`). ~~Corrected by whoever next edits those files.~~
  *Action (m2)*: both corrected in place on `claude/findings-docs-fix` (PR 635, into `claude/release-v0`); "whoever next edits" was not an action.

## The integrity check's six findings, at today's code (m4)

`docs/reviews-2026-11-13.md:73-75`: "The review's six findings are unfixed. The first: a frame refused as not as coded leaves the previous frame's
green ✓ on screen." The six are `docs/reviews/oq-integrity.md` §Findings on `claude/oq-integrity-build` (PR 368, open, unmerged), and its fixes review's
F1. Read at `claude/release-v0` `55da266aa`, where the view's label carries no ✓ (`client/viewer/screen.js` `LABELS`: "AV1 view") and the per-frame check
covers the exact frame only (`client/decode/decoder.js` `checked`).

| # | finding | today | verdict |
| --- | --- | --- | --- |
| 1 | a refused frame leaves the previous frame's green ✓ | a withheld frame paints nothing (`controller.js` `repaint`, `paint(null)`) and the label is reset (`viewer.js` `unshown`); no ✓ on the view | **excluded**: fixed in the product |
| 2 | the gate does not hold the mended frame (M3: the first route's samples labelled exact) | `decoder.js` `checked` decodes a mismatch once more and keeps `again`; **M3 at today's code** (`return { ...r, exact: true }` for the second match) passes every `client/**/*.test.mjs` (run here, 12-22 about 16:34 UTC; a control mutant of the first match fails `decoder.test.mjs`) | **kept, rowed**: MENDED-FRAME-TEST, with its review |
| 3 | the gate does not hold the page's wiring | the wiring it named (`reconstruction`, *Optimal quality ✓*) is not in the product; the lossless labels are held by `screen.test.mjs:38-42` and `demo-check.mjs:143,162,214` | **excluded**: its code is not in the product |
| 4 | a `coding_error.py` mutant survives | no `coding_error.py` in the tree | **excluded**: PR 368 only |
| 5 | the inter-unit byte-flip row does not show the digest at work | PR 368's lab rows | **excluded**: PR 368's evidence, not the product |
| 6 | cost rows against I1's protocol (first picture not weighed, unbalanced interleave) | I1 is not in the product | **excluded**: PR 368's evidence; weighed again only if the owner takes it |
| F1 | a window drag on a refused frame throws | `shown` is `null` on a withheld frame and `dragFrom` reads `shown?.i` (`viewer.js:179`) | **excluded**: fixed in the product |

Measured here: one mutant and one control, node on this container; nothing else run. A reader pays for finding 2 only if the second decode
regresses: a frame whose digest failed would be labelled *✓ Lossless*.

## Limits

Read only, by five read-only sweeps (one per area) and the author's own check of rows 1, 3, 4 and the one-liners' code lines. A
finding stated only as theory was not kept unless measured elsewhere. The queue's Results before 2026-11 were not read. A
"no row" is a grep of every `docs/queue-*.md` at `bfd8d9a2c` for the finding's subject; a row named otherwise may be missed.

## For the owner, in plain words

Six problems were found and written down earlier, and nothing was done about them. They now have repair rows, each with a
review. The two that matter most to a reader are these. First, when a phone changes network while someone reads, the viewer
notices the broken connection after about six and a half seconds instead of three, and later breaks in the same visit take
longer still. Second, pressing *Lossless* while the view is still downloading costs one to two seconds. You already chose the
remedy for that in December, and it was never brought into the product. The other four are smaller: a decoder crash can leave
a few slices black, AV1 pages download a decoder they usually don't use, a newer compiler decodes faster, and one failed page
keeps a background worker running. Sixteen more lines follow, each with what decides it: most need your yes, a measurement or a design. Two of them, the 100 ms initial RTT and the PGO build, need only your yes.

*Added after the review (12-22).* Of six older findings against the lossless check, one still holds: nothing in the tests would notice if the
viewer, after a second decode, labelled the first (wrong) picture *✓ Lossless*. A row now writes that test. Four out-of-date lines in the documents
were corrected, and the 100 ms initial RTT needs a new pull request, since the old one was closed.
