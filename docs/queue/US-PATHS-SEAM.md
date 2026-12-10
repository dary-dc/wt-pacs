state: done
started: 2026-12-10 14:50 UTC
heartbeat: 2026-12-10 14:53 UTC
by: pNDm84KU
outputs: this status file (the inventory); nothing moved, built or run; no PR
## Resume
2026-12-10 14:53 UTC: done. Nothing to resume. Next: US-PATHS-SEAM-REVIEW (a session other than pNDm84KU).
2026-12-10 14:52 UTC: graphs of both branches read (scratchpad import walk), sizes taken; merge-tree of release-v0 and us-element-play conflicts in 3 files. Next: write the table and prose here.
2026-12-10 14:50 UTC: claimed. Next: list every module the ultrasound view touches on claude/release-v0 and claude/us-element-play, with line counts; then the interface, delivery seam, build-time split, drift list.
## Result

**What was read.** `claude/release-v0` at `71a3c6d7e` (the incumbent: the worker decoders) and `claude/us-element-play` at
`0110af423` (the element path, `?play=element`, from `4c07d34da`, 100 release commits behind); the modules found by walking
the imports from `client/viewer/index.html` (static, dynamic and `new Worker(new URL(...))`), sizes by `wc -l`. Nothing run,
moved or timed; fixtures none. Labels: **read** (in the code at those commits), **derived**, **theory**.

**One fact first (read).** On `claude/us-element-play` the element does **not** load over HTTP: it takes the same coded AV1
frames from our downloader over WebTransport (`decode: false`, the whole clip wanted, `viewer.js`), and `element.js` writes them
as fMP4 into a `MediaSource` inside the view worker. An element with `src` set to an MP4 URL (H3-ARMS-DESIGN's C1e) has no code
in the product yet: no MP4 is written at ingest or deploy, and `deploy/nginx` serves no media bytes (metadata and the transport
file only). And `git merge-tree` of the two branches today conflicts in `av1-webcodecs.js`, `view-worker.js` and `viewer.js`.

### The inventory (lines: release / element branch; "+n" lines the element adds inside a shared file)

| module | lines | role | owner |
| --- | --- | --- | --- |
| server (`server/src/**`, both stores, read path, transport, WebSocket) | 8 856 / same | serves coded frames by index, fill and ask | **shared**, unaware of the path (no change on the element branch) |
| `deploy/nginx`, `server/dev-server.py` | — | page, metadata, transport file | shared; element +1 (CSP `media-src blob:`, dev server only) |
| `ingest/coded-frames/ingest.py` | 372 / 396 | `.sbnd` and metadata | shared; element +33: 8-bit grey coded 4:2:0, the sequence header in the metadata (the element's constraint, read by both) |
| `client/viewer/` page: `head, pair, dial-link, screen, slider, touch, strip, visit-report, fullscreen`, `index.html` | 716 | chrome, links, the pair's refusals, labels | shared; element +1 `screen.js`, +5 `index.html` (the `<video>` box) |
| `client/viewer/viewer.js` | 466 / 470 | the opening, intents | shared; element +30: `elementFor`, the dial skipped, `decode:false`, the button's listeners |
| `client/view/view.js` | 195 / 214 | the page's view API | shared; element +24: seven methods return early into `ElementPlayer` |
| `client/view/view-worker.js` | 153 / 171 | the worker's host | shared; element +23: `ElementSource` in place of the store, `cover` |
| `client/view/controller.js` | 476 / 481 | ≈ lines 24-320 the window, want and fill (**worker path**); ≈ 321-431 quality and the exact frame; 433-476 display and `valueAt` | **mixed**; element +5 `holdView` |
| `client/view/store.js` | 130 | decoded window | worker path |
| `client/view/clock.js` | 85 | `now` (both), `Cine` (worker path) | mixed |
| `client/paint/paint-worker, settle, voi, reference` | 422 | the canvas | shared (the element's paused cover and the exact frame paint here) |
| `client/transport/downloader, consumer, cache` | 1 314 | bytes, the decode dispatch, the cache | shared; the decode dispatch is the worker path's, switched off by `decode:false` |
| `client/transport/ts/` `frame-session, session, ws-session, race-session, wire` | 707 (source) | the carriers | shared |
| `client/decode/decoder.js, frame-buffer, xxh3, wasm-glue, htj2k`, OpenJPH 260 KB | 266 | decode worker; HTJ2K | shared: the exact frame decodes here on both paths |
| `client/decode/av1, av1-frame, av1-dav1d, av1-webcodecs, av1-probe`, dav1d 623 KB | 498 | AV1 decode | worker path (`av1-webcodecs.js` +3 on the element branch is a lab lever, not the element's) |
| `client/decode/av1-payload.js` | 180 | AV1 payload and sequence header parse | shared (the element reads the codec string from it) |
| `client/view/element.js`, `element-page.js`, `client/decode/fmp4.js` | 415 | MSE source, the `<video>` and its clock, fMP4 writer | element path |

### The seam, in one screen

**What the page asks a path (derived from the calls `viewer.js` makes and the seven `view.js` methods the element intercepts).**
`open(meta, start)` → ready, or refused with why (each path judges itself: `unplayable(meta)` today); `show(i)`; `play()`,
`pause()`, `playing`, `current`; `exact()` (the press); its events (`progress`, `shown {i, quality}`, `withheld`, `failed`,
`renderer`); `metrics()` and the cine log; `close()`. Everything else the page calls (`setDisplay`, `resize`, `valueAt`,
`repaint`, `connectExact`, `strip`) belongs to the canvas and the exact frame, which both paths use. So the narrowest seam is
three parts, not two: **the page ↔ a path** (the list above); **a path ↔ the exact frame** (the pair, its own downloader and
HTJ2K decode, the controller's quality and exact rules, the painter: one copy, which both call; the element hands it a slice
index and, paused, the video's picture as a provisional view); **a path ↔ its bytes**. Each path then owns everything specific
to it: the worker path its decoders' start, store, window, `Cine` and teardown; the element its `MediaSource`, fMP4, `<video>`,
frame callbacks and teardown. Today the element is carried by the incumbent instead: it lives in branches inside `view.js`,
`view-worker.js`, `viewer.js` and the controller (≈ 80 lines), and the controller holds the worker path's window and the shared
exact rules in one class; separating them is the structural change the seam implies (**theory**, not sized beyond the line
ranges above).

**The delivery under a path (read).** `viewer.js`'s `delivery` is not the wire: it picks the series form (`view`, `exact`,
`level`, `pair.js`). The wire is already abstracted one level down: `FrameSession` (`client/transport/ts/frame-session.ts`)
holds waiters, the fill and the envelope reader, and a carrier only dials, sends four messages (`request_frame`,
`stream_frames {from, to}`, `end_stream`, `frame_error`) and feeds bytes; WebTransport, the WebSocket mapping and the race are
three carriers, picked by module path (`cfg.transport`). An HTTP/3 `fetch()` carrier fits that shape (**theory**) if the server
answers with the envelope (arm G: `request_frame` one GET, `stream_frames` one streamed GET, `end_stream` an abort); against a
stock server (arm S) it also needs each frame's offset and length from a manifest, since the bytes carry no envelope. An ask
cannot jump a running GET's order: it is a second request beside it (TRANSFER-OPTIONS §8.2). **An element with `src` as a URL
does not fit this seam**: it fetches its own bytes, so it sits above delivery, at the path level, and uses delivery only for
the exact frame; it needs an MP4 per series written at ingest or deploy and an nginx location serving it with ranges.

**Shipping one path at build time (read, then theory).** The client is served unbundled: `deploy/web-files.sh` copies a file
list, and the element's three modules load only under `?play=element` (dynamic imports). Three costs, smallest first:
(1) leave the three files out of the list: no new code, but ≈ 80 element lines stay inline in shared files and `?play=element`
would fail on a missing module rather than be refused by name; (2) one module per path behind one import, the choice written by
the deploy script, with an absence check like the existing `scripts/check_lab_absent.sh` and
`client/scripts/check_telemetry_absent.sh`: needs the seam first; (3) bundle the client with `--define`, as
`client/transport/ts/build.sh --product` already bundles the carriers: the largest change, and it touches how `head.js` fetches
ahead. An element-only build keeps HTJ2K, OpenJPH and `decoder.js` (the exact frame) and drops the AV1 decoders and dav1d's
623 KB; `head.js` fetches dav1d ahead for AV1 metadata today, so it would need the build's choice too.

**What would drift if copied (derived).** The exact frame (pair checks, digests, the controller's quality rules, the HTJ2K
decode); the painter and its display state; the downloader, cache and carriers; `av1-payload.js`'s sequence-header parse
(the ingest's Python `sequence_obu` already parses the same OBU a second time); an fMP4 writer, if an HTTP element path writes
its MP4 at ingest in Python beside `fmp4.js` in JavaScript; the page chrome and the visit report's fields.

**Limits.** A reading of two commits, not a run; sizes are lines, not bytes on the wire (but the two WASM builds); the
controller's split is by method ranges, not measured coupling; no recommendation on the organisation, as the row asks.

**For the owner, in plain words**: both ways of playing ultrasound already share almost everything: the server, the
connection, the page's buttons and labels, and above all the machinery that fetches and checks the exact frame. What differs is
small: about 500 lines of AV1 decoding and the decoded window for our path, about 400 lines (the video element, its media source
and the MP4 writer) for the element. But today the element is built inside our path: our view's code has branches that hand
control to it, so one carries the other. The clean cut has three parts: what the page asks a player (play, step, show the exact
frame, its numbers), the exact frame as one shared service both players call, and the bytes underneath, where the connection
is already a plug-in (WebTransport, WebSocket, and HTTP/3 could be a third). An element fed by a plain web address is different:
it fetches its own video, so it skips that bytes layer for the clip and still uses it for the exact frame. Shipping only one
path can be done cheaply by leaving files out, or properly by putting each path behind one import that the deploy chooses;
that second way needs the cut first. Nothing to decide here; your organisation decision comes with the review.
