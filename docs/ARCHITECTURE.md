# Architecture — the client above the transport

## The system, one screen per flow

Drawn 2026-12-01 by row SYSTEM-FLOW (`claude/work-ledger:docs/queue-2026-11-30.md`) **from the code** at
`claude/eval-release` `1fdb51eb`, not from the docs; corrected 2026-12-02 by SYSTEM-FLOW-FIX against the code at
`9be698166` (SYSTEM-FLOW-REVIEW's findings, PR 451; PRs 452–460 and 463 merged since); the browser's flows redrawn
2026-12-06 against `claude/release-2026-12-04` `abc59e2c7`, the page view gone. Where the docs and the code
disagree it says so (§Where the docs and the code disagree). Costs on an arrow are labelled **measured** (the document
named, with its fixtures), **derived** or **theory**; an arrow with no label has no number. Nothing here was run for
this section. The fixtures behind every measured label are few: the three timed DBT volumes `dbts_a1`, `dbts_b1`,
`dbts_c1` and the lab's sets, on one cloud host of 3 or 4 cores, headless Chromium with SwiftShader unless a label
says GPU or phone; no real link, no breast cine.

### The parts, and the thread each runs on

From the hospital to the disk (the PCS is another team's; this repository starts at the carrier):

```mermaid
flowchart LR
  pcs["PCS (another team's)<br/>receives DICOM, encodes"] --> sender["sender (carrier/sender)<br/>tar: package, metadata, series.sbnd<br/>named by its XXH3"]
  sender -- "HTTPS upload" --> carrier["carrier<br/>writes incoming/"]
  carrier --> recv["pacs-receiver<br/>checks XXH3 of each group, the bundle, frame counts"]
  recv --> disk[("ROOT/&lt;study&gt;/&lt;series&gt;.sbnd<br/>+ study.db (SQLite)")]
  lab["lab and demo route: from-parser / from_dicom.py<br/>exact HTJ2K .sbnd with digests + sourceFingerprint;<br/>optional AV1 view .sbnd with lossy + exactSeries"] --> disk
```

The product route carries one `series.sbnd` a package; **nothing on it makes the AV1 view series** (the receiver's
step 9, deriving it, is not built), so today the view series and its exact series come from `from-parser
--optimal-quality Q --group G` (`ingest/from-parser/src/main.rs`). A bundle is `SBND`, a 12-byte index entry a frame,
the metadata JSON, then the coded frames (`common/series-bundle`). The frame digest is the XXH3-64 of the decoded
samples, written by the ingest into the exact series' metadata. `from-parser` checks the source's samples against it
before it codes the view (`from-parser/src/main.rs` `code_group`); a decoded frame is checked by the client alone.

From the disk to the browser:

```mermaid
flowchart LR
  subgraph web["static host: nginx :8765 or :443 (dev: server/dev-server.py)"]
    files["/ , /client/ , /series/metadata , /wt/dev-transport.json"]
  end
  subgraph srv["series-server :4433, the AV1 view (tokio, multi-thread)"]
    conn["a task a QUIC connection, ALPN h3, or wt-pacs/1 under --raw-quic"] --> asks["ask reader task (control stream)"]
    asks --> plan["planner: up to 8 asks in hand;<br/>any message ends a running fill"]
    plan --> read["read path: preadv2(RWF_NOWAIT), misses to spawn_blocking;<br/>tiles: an io_uring ring of depth 4 on first miss"]
    read --> pool["frame pool (64 spare buffers kept for reuse)"] --> link["link: head, then body, on a uni stream of its own, asks ranked first"]
  end
  disk[("ROOT/&lt;study&gt;/&lt;series&gt;.sbnd")] --> read
  ws["--websocket: the same bytes over TLS on the same TCP port (off by default)"] -.-> srv
```

The two series of a pair are **two series of one `--root` server** (`EVERY_SERIES`, `deploy/README.md` §Several
series), each named by its own transport file; only the metadata's `exactSeries` links them, and the page's `checkPair` refuses a pair not of the
same source. The server sends no manifest: the page fetches the metadata from the static host. Streams only, no
datagrams; a frame is copied once, page cache into a pooled buffer, which quinn holds until acknowledged (WIRE §The
send path). No measured cost of the read path or the receiver's steps is in these documents.

In the browser (redrawn 2026-12-06 from the code at `claude/release-2026-12-04` `abc59e2c7`: one view, the view
worker; the page view was removed 2026-12-02, its last commit tagged `view/page-last`):

```mermaid
flowchart LR
  subgraph main["page: main thread"]
    viewer["viewer.js<br/>keys, wheel, slider, finger, status line, lossless button"]
    viewobj["View (view.js)<br/>intents out, events in"]
  end
  subgraph vw["view worker (view-worker.js)"]
    wctl["Controller + FrameStore<br/>the want, the memory window, the cine's timer"]
    wcons["DownloaderClient (consumer.js)<br/>one for the view, one for the exact series"]
    wpaint["paint module (WebGL2)"]
  end
  subgraph dl["downloader worker (one a page)"]
    rec["records, queue, want, runs, asks, survival"]
    cache["cache: coded bytes + their XXH3-64<br/>OPFS, a file a frame (memory where refused)"]
    sess["TransportSession (TS or WASM)<br/>control bidi + media uni"]
  end
  dec["decoder workers, nested, up to 3<br/>HTJ2K: OpenJPH WASM, AV1: WebCodecs, dav1d WASM after a refusal<br/>XXH3-64 check against the frame digest"]
  dlx["the exact frames' decoder<br/>entries N.., 1 decoder, the same cache"]
  viewer --> viewobj
  viewobj -. "intents and calls (postMessage)" .-> wctl
  wctl -. "events: renderer, progress, shown, withheld, waiting, failed" .-> viewobj
  viewobj -- "start {want: the first want}, dial (the page starts and dials it)" --> rec
  wctl --> wcons
  wctl --> wpaint
  wcons -- "want, ack, telemetry, check, close (a MessagePort the page linked)" --> rec
  rec <-- "read before the wire, write once decoded, when quiet" --> cache
  rec --> sess
  rec -- "decode {coded bytes, transferred}" --> dec
  dec -- "frame {ArrayBuffer, transferred; exact} on the pixel port" --> wcons
  wcons -- "ask N + i (on Lossless; a pressed slice again when near)" --> rec
  rec -- "decode an exact frame" --> dlx
  sess == "WebTransport (QUIC, UDP); ?exact= names the exact file" ==> server(("series-server"))
```

**One view.** The controller, the frame store, the downloader's client and the painter run in one view worker; the
page sends intents and hears events, never a frame (`client/view/view.js`, `view-worker.js`). A `?view=` link opens
it (*corrected 2026-12-22*: refused by name until then). The page starts the downloader worker and links it to the view worker by a `MessageChannel`; it
also posts `start` and `dial` itself, the first want riding the start, so the dial does not wait for the view
worker (`view.js` `#link`; [`adr/frame-path.md`](adr/frame-path.md) §3, *Proposed: the page dials*). The cine runs on
the view worker's own timer (`clock.js` `Cine`, source `timeout`); the other tick sources (`raf`, `channel`,
`wait`) were deleted 2026-12-22, never run since 2026-11-19; the last commit holding them is `b1c7a996f`.

**What crosses each hop.** Coded bytes cross once, downloader → decoder, transferred (no copy); pixels are written
once by the decoder into an `ArrayBuffer` it transfers, decoder → view worker, on a port the downloader handed out, so
the downloader never touches them (*corrected 2026-12-03*: a `SharedArrayBuffer` until then, which piled up uncollected in a
cine past the window, [`client/evidence/navigation-memory.md`](client/evidence/navigation-memory.md) §7) (`decoder.js`, `consumer.js`). Measured cost of a relay through the downloader,
had pixels gone that way: ~0.1–0.2 ms quiet, unbounded under a busy worker (§What a thread hop costs, **measured**,
workers standing in for decode, no transport).

### Opening a study to the first picture

```mermaid
sequenceDiagram
  autonumber
  participant P as page (viewer.js, View)
  participant S as static host
  participant W as view worker (controller)
  participant D as downloader worker
  participant K as decoders
  participant V as series-server
  P->>W: View.boot(): the view worker's script loads while the page fetches
  P->>S: GET /series/metadata, /wt/dev-transport.json (head.js, in parallel)
  P->>S: preload the codec's modules and WASM (named by the metadata)
  S-->>P: metadata {frameCount, codec, digests | lossy + exactSeries}, {wt_url, cert_sha256}
  P->>S: GET the exact series' metadata and transport file (pairing, beside the dial)
  P->>W: start {OffscreenCanvas, meta, size}
  P->>D: new Worker, link {port}, start {config: decoder, digests, groupLength, cache, want: the first want}
  D->>D: open the series' cache (OPFS), awaited before the first want and the dial
  D->>K: spawn up to 3, init {decoder, digests}, each answers ready
  P->>D: dial {url, certHash}
  P->>W: connect {port}: the view worker's DownloaderClient joins the dialled downloader
  D->>V: CONNECT url?ask=fill:A-B (the opening ask rides the URL, a frame kept in the cache is read, not asked)
  V-->>D: session accepted, SETTINGS early
  D->>V: open the control stream (bidi)
  D-->>W: started
  W->>W: the painter takes its WebGL2 context, a task after the dial
  V-->>D: media uni: [len][index][codestream] for A, A+1, ...
  D->>K: decode {index, bytes transferred}
  K-->>W: frame {pixels transferred, exact true | false | unchecked} on the pixel port
  W->>W: take, store.put, paint frame 0 (gl: upload, pass 1 windows it through the table into a texture, pass 2 places it)
  W-->>D: ack {index, gen}
  W-->>P: shown {i, quality}, the label
  P->>P: the pair's check passed: exactOnView, the lossless button shown
```

Costs. A cold open is ~2.1 round trips to the session and ~3.1 to the first byte with early SETTINGS (**measured**,
native through the relay at 40–160 ms; in a browser 2.1–2.5 to the session, §The session open). The opening ask
saves 1.06–1.52 round trips to the first frame (**measured**, §The session open's table). First picture from
navigation, Q 8 G 8, one run each: 322, 548 and 307 ms on the three DBT volumes, 473, 762 and 474 ms in the first run
(**measured**, `client/README.md`, before the one view, loopback, SwiftShader, no real link). A paint on a
GPU: 0.34 ms at 512², 5.73 ms at 4096×3072, almost all the texture upload (**measured**, §Paint, an integrated
laptop GPU). Round 2's phone, timed as round 1 timed it, read a difference of +0.8 ms [−12.7, 18.9] between the view
worker and the removed page view, a tie (**measured**, VIEW-DECISION). The pair's check holds the
lossless button, not the first paint: a failed check leaves the view and offers no exact frame (*changed 2026-12-04*,
[`client/evidence/pair-check-place.md`](client/evidence/pair-check-place.md)).

On the server, per session (`server/src/transport/server.rs`): the ALPN routes the connection; under `--root` the
URL's `/<Study>/<Series>` picks the bundle, or the session closes with code 1–5 (every bundle today is v1 and carries
no digest, so any `?digest=` is refused, code 3, before any open, `series_tree.rs` `find`); `?ask=fill:A-B`
is served at once, behind the accept; then the client's control stream feeds the planner. On SIGTERM the server
closes its QUIC endpoint (`STOPPING`, every WebTransport session; WebSocket sessions are not closed by it) and
waits up to 250 ms; it keeps no session state, so a restarted server is followed by
the client: the downloader re-reads `/wt/dev-transport.json` for the new certificate and re-asks exactly what its
records still owe (§An open page follows a server restart, §Re-dial and re-issue).

### The fill

```mermaid
sequenceDiagram
  autonumber
  participant C as controller + store (view worker)
  participant D as downloader
  participant V as series-server
  participant K as decoders
  C->>D: want {indices in order, decodeFirst} (replaces the last want, nothing owed is dropped)
  D->>D: serveWant: a kept frame is read from the cache, never asked
  D->>D: head first, a run while the want ascends ≥ askDepth (4) and nothing is owed
  D->>V: stream_frames {from, to}  (or up to 4 request_frame asks)
  loop each frame of the run, in order, a uni stream each
    V-->>D: [len][index][codestream]
    D->>K: decode (≤ 2 outstanding a decoder, a group's frames to the decoder that took its keyframe)
    K-->>C: frame {ArrayBuffer, transferred, exact} (pixel port)
    C->>C: store.put: held within 256 MiB, else the farthest let go
    C-->>D: ack {index} (the record is forgotten)
    K-->>D: done {wire buffer back to the ring}
    D->>D: its coded bytes kept in the cache (exact true, or unchecked as a view frame), written once nothing is owed
  end
  D->>V: the next run once every frame of this one has arrived
```

The downloader keeps a record per owed frame (`wire` → `queued` → `decoding` → acked), and the wire carries one
contiguous run at a time (`downloader.js` `nextRun`). **The want stops at the memory window**, the series' decoded
frames that fit in 256 MiB (`controller.js` `memoryWindow`), so a series larger than the window is not held whole: a
frame let go is wanted again when the reader comes back, and the downloader reads it from its cache instead of the
wire (`cache-plan.md` §11.1, path 1; since PR 458). The fill adds nothing measurable with the viewer painting:
×0.994–1.004 of the page without paint on the fixed links and LTE; home Wi-Fi's own spread ran ×0.86–1.53 at n = 2–7
(**measured**, §The viewer, CT series, headless Chromium 141 on 3 cores, before the one view). Every slice received by 1.7–5.1 s on the three DBT volumes
(**measured**, `client/README.md`, DEMO-E2E and DEMO-E2E-2, loopback, Q 8 G 8, one run each). With three decoders the downloader's loop hands
a frame on in 0.04 ms (**measured**, §The downloader variant during a fill).

### A jump

```mermaid
sequenceDiagram
  autonumber
  participant P as page
  participant C as controller + store (view worker)
  participant D as downloader
  participant V as series-server
  P->>C: show {i} (key, wheel, slider, finger)
  alt frame i held, or withheld
    C->>C: repaint (a withheld frame paints the cleared canvas, at most one paint in flight and one waiting)
  else not held
    C->>D: want [i's group first, then the nearest groups, whole] (store.want, only if the misses changed)
    D->>D: kept frames read from the cache, the running run's frames marked ended
    D->>V: request_frame i, and the want's next, up to askDepth (4) − owed asks
    Note over V: any message ends a running fill between two frames
    V-->>D: frame i
    D->>V: the remainder as a new run (or asks), once no ask is owed
    D-->>C: frame i decoded (pixel port) → take → paint
  end
```

Every step goes through the want: `Controller.show` → `store.want` → `downloader.js` `setWant` → `serveWant`. The
downloader's `ask` command, the page view's direct ask, is reached in the product only by the exact series' client
(§The exact frame on request); `fill` and `cancel` are deleted (§Messages). **The server has no
notion of groups**: it serves exactly the frame asked (`planner.rs`). The group is the client's: `wholeGroups` asks every frame of a
group the jump touches, from its keyframe, or from the group's first frame a decoder already takes on (since PR 453),
so at G > 1 a mid-group frame costs up to G decodes. `End` mid-group painted in 170–305 ms on `dbts_a1` and `dbts_c1`
at G 8 and 16 (35–44 ms at G 1), and in 463 and 1096 ms on `dbts_b1` (2560 × 3328) (**measured**, `client/README.md`,
on demand, SwiftShader, loopback, one run each, before the one view). Of the refetches found on this path, the group in flight restarted at
its keyframe is fixed (PR 453); the two-frame rock is the memory window's one-frame margin, now read from the cache;
the four backward waits are the link's (**theory**, `docs/lines/client.md`); a group still decoding when the want
moved, asked again from its keyframe, is fixed (PR 471).

### Cine

```mermaid
sequenceDiagram
  autonumber
  participant P as page (View)
  participant W as view worker (Cine, controller)
  participant G as paint module
  P->>W: play {fps, t0}: fps from frameTimeMs, cineRate, else 10
  loop the view worker's timer, each frame due at t0 + i / fps
    W->>W: Cine.tick: the frame due now, a late tick skips to it
    W->>G: show(i): paint it if held, the cleared canvas if withheld, else it is wanted and painted on arrival
    W-->>P: shown {i} (the page's current frame follows it while playing)
  end
  P->>W: pause
```

Cine is the view worker's own timer (`clock.js` `Cine`, source `timeout`, since PR 466): each tick paints the frame
due at its time, once, so a late tick skips frames rather than falling behind; the paint coalesces to one in flight
and one waiting (`controller.js` `repaint`). Under a busy page (100 ms of work every 250 ms, synthetic) round 1
measured the view worker dropping no cine frame where the page view dropped 7 in 100, 24 of 24 pairs; round 2, worker
− page, −6 frames of 100 [−9, −6] on the phone and −5.5 [−6, −4] on the laptop's GPU (**measured**, cells 3 and D,
`claude/phone-run-2` `read.txt`, as summarised in `claude/work-ledger:docs/queue/VIEW-DECISION.md`; one phone, one
laptop, home Wi-Fi). That decided the view.

### Window and level

```mermaid
sequenceDiagram
  autonumber
  participant P as page
  participant C as controller (view worker)
  participant G as paint module
  P->>P: pointermove: width += dx·k, center += dy·k (k = width / 256)
  P->>C: display {window, invert, pose}
  C->>G: paint the same frame, same = true
  G->>G: no texture upload, the window table (256 wide) re-uploaded, pass 1 re-windows the frame into its texture, pass 2 places it
```

No frame crosses for a window change: the samples stay on the GPU and only the lookup table moves. A new window costs
the gl route under 0.1 ms at every size (**measured**, §Paint, integrated GPU). A drag starts only on the frame shown
(`viewer.js`: `shown?.i` must be `view.current`; a withheld frame has none). Window and level during a fill was round 2's cell W on the phone: a tie on its judged measures, its fill recorded,
not judged (**measured**, VIEW-DECISION).

### The exact frame on request, and its check

```mermaid
sequenceDiagram
  autonumber
  participant P as page
  participant C as controller (view worker)
  participant X as downloader (the view's)
  participant V2 as series-server (the view's session, the exact file beside it)
  participant K as the exact frames' decoder (HTJ2K)
  P->>C: Lossless pressed: exact
  C-->>P: shown {quality "asking"}
  C->>X: ask N + i (requestFrame)
  alt kept in its cache
    X->>X: read, the coded bytes' XXH3-64 checked
  else
    X->>V2: request_frame N + i
    V2-->>X: [len][N + i][the exact file's entry i]
  end
  X->>K: decode
  K->>K: XXH3-64 of the samples against digests[i], on a mismatch one more decode on another route
  K-->>C: frame {exact true | false, reason}
  alt exact true
    C->>C: hold it in the store in the slice's place, the view frame let go
    C-->>P: shown {quality "lossless"}: ✓ Lossless
  else the ask lost (the session went and a command's own dial failed), the first time
    C->>C: wait 1 s, ask once more
  else a slice already shown exact, its ask lost
    C-->>P: waiting {i}: the last picture stays, asked again after 1 s while near
  else false, no digest, a refusal, or lost again
    C-->>P: failed {frame i, "lossless: …"}, the view frame wanted again, label: Lossless check failed · AV1 view shown
  end
```

The exact frames are entries `N..2N−1` of the view's own session, N its frame count (*changed 2026-12-25*: a second
session with its own downloader before, [`client/evidence/exact-frames-as-further-indexes.md`](client/evidence/exact-frames-as-further-indexes.md)
§Brought to the release): the dial's `?exact=` names the exact series' file, which the server reads entry `N + i` from;
the downloader asks them beside the fill, never into the want, on one decoder of their own, set up once the pair's
check passes (`viewer.js` `exactOnView`), and asked only for slices the reader pressed. **A slice asked exact has one
picture from then on** (the owner's rule of 2026-12-03): once checked, its exact frame takes the slice's place in the
store (`controller.js` `#hold`, `store.js` `hold`), and the slice is never wanted from the view again
(`store.exactSlices`). While the reader moves, a pressed slice whose exact frame is no longer held is asked again,
one unpressed ask at a time, the slice under the hand first, else the nearest in the want (`#askExactAhead`). A lost ask is asked once more, 1 s later; a slice already shown
exact whose ask is lost waits, *not ready*, and is asked again while near; a refusal or a failed check is never asked
again (`#fetchExact`, `#wait`, `docs/client/design.md` §Decided). Painted 54, 164 and 65 ms after `l` on the three
DBT volumes, 83, 239 and 113 ms in the first run (**measured**, `client/README.md`, loopback, SwiftShader, one run
each, before the cache and before the slice held exact). The label says *Lossless* only for a frame of the exact series whose digest matched
(`controller.js` `quality`; the words, `screen.js` `LABELS`).

### A refused frame

```mermaid
sequenceDiagram
  autonumber
  participant V as series-server
  participant D as downloader
  participant C as controller (view worker)
  participant P as page
  V-->>D: frame_error {frame_index, reason} on the control stream (out of range, a fill outside the series, an empty series)
  D->>D: fail(index): record, want and order dropped, serveWant goes on
  D-->>C: failed {index, reason, lost}
  alt lost (the session went and a command's own dial failed), however many times
    C->>C: owed again: the want sent again 1 s later, one timer for every lost frame, with i in it while the reader is near
  else a refusal or a decode failure
    C->>C: store.withhold(i): out of every later want, for the session
    C->>C: frame i current: paint(null), the canvas cleared
    C-->>P: withheld {i}: the mark and the quality label cleared
  end
  C-->>P: failed {scope frame, i, reason} → status line "error: frame i: …"
  Note over V,D: a series refused at open (bad name, not found, changed, unreadable, busy) closes the session with a code
  Note over D: a decoder crash or 10 s silence: a new decoder, the frame dispatched again from the cache or the wire, failed by name, not lost, on the 2nd loss
  Note over D: a decode that fails, or a frame whose predecessor in its group never decoded: failed by name
```

Since PR 452 (`controller.js` `refused`, `store.js` `withhold`) a frame the downloader could not deliver is
**withheld for the session**: never asked again, and painted as the cleared canvas; the view does not keep what it
showed. A `lost` frame is never withheld: it stays a miss, wanted again 1 s after the loss while the want names it (`#rewant`;
[`client/evidence/a-frame-lost-in-an-outage.md`](client/evidence/a-frame-lost-in-an-outage.md); until 2026-12-06 it was asked
once more and then withheld, which blanked every slice owed through an outage longer than the re-dials). A depth-cut series' frame decoded at
the wrong depth is refused the same way (`take`). The jump and the cine treat a withheld frame as paintable
(`#paintable`: held or withheld), so neither waits on it. A frame over the GPU's largest texture is refused by the
painter by name, the canvas cleared (PR 456, `paint-worker.js` `paint`): the status line reads
"error: worker: paint: a W × H frame is over this GPU's largest texture …".

A frame whose check reads `exact: false` is **withheld** like a refused one, on every delivery: never painted, the slice
marked *NOT EXACT — <reason>, not shown*, never asked again (`controller.js` `take`; built 2026-12-05, row 2 of §Where the
docs and the code disagree). A refused series closes with code and reason (WIRE §Refusing a
series), but over WebTransport the page sees only "Connection lost." (**measured**, Chromium 153, WIRE).

### Where the cache sits

```mermaid
flowchart LR
  s2["controller + store (view worker)"] -- "want" --> d2["downloader"]
  d2 -- "a frame kept and no record: a 'reading' record, read, never asked" --> c2["cache: OPFS, a file a frame<br/>coded bytes + their XXH3-64<br/>(memory, up to 256 MiB, where OPFS refuses)"]
  d2 -- "decode did not fail (exact true, or unchecked as a view frame): written once nothing is owed" --> c2
  d2 -- "only what the cache lacks, or a kept copy refused on read" --> w2["the wire"]
  d2 -- "an exact frame, entry N + i: the same, in the same cache" --> c2
```

**Built and merged** (PR 458, `claude/eval-release` `f4d17359f`; `client/transport/cache.js`,
[`client/evidence/cache-plan.md`](client/evidence/cache-plan.md) §11.5–§11.6): the cache is the downloader's, the exact frames' entries `N..` included, on by default
(`viewer.js` `cacheOf`, keyed by the session URL and the series' identity, so a re-ingested series keeps nothing).
Every way to the wire (`serveWant`, `addToFill`, `askFor`, `again()`) asks the cache first; a read whose XXH3 is wrong,
or a file gone, is a miss and goes to the wire once. Writes wait until nothing is owed, queued or decoding, so they
never compete with a fill. **No eviction** from the device's store (the owner's answer, Amendment 2 (c) of the week's
queue); keeping view frames whose decode did not fail is provisional (`cache-plan.md` §11.11 question 3). A revisit
reads and decodes local bytes instead of the wire: 0.53 ms a read on Chromium against round trips of tens to hundreds
of ms (**measured** read, synthetic frames, as quoted in `cache-plan.md` §11.5; the comparison **theory**). The decoded memory window
(256 MiB) still lets frames go; one wanted again comes from the cache's coded bytes. The view worker's decoded cache
and its lab writers (`?writer=`) are gone, in history at `709c3096`.

### Where the docs and the code disagree

At `1fdb51eb`, checked again at `9be698166` and at `abc59e2c7` (2026-12-06, rows 1 and 4 closed there); each open row is a pointer for the doc's owner.

| # | the docs say | the code does |
| --- | --- | --- |
| 1 | *(closed: PR 466 moved the cine onto the view worker's timer; `docs/client/design.md` corrected 2026-12-06)* `docs/client/design.md` §What it is: the cine clock in the view worker | the product's cine runs on the view worker's own timer (`clock.js` `Cine`, source `timeout`); the other tick sources are a lab's |
| 2 | *(closed by EXACT-FAILED-BLOCKED, 2026-12-05)* `design.md` §Rules: "a mismatched exact frame is … blocked, never painted" | `controller.js` `take` withholds a frame checked `false` on every delivery: the slice clears, marked *NOT EXACT — <reason>, not shown*, never asked again in the session; under a pair the exact frame that fails was already not painted (`showExact`) |
| 3 | *(closed by PR 458)* `design.md` §Rules: "the cache stores only frames checked `true`"; glossary *client cache* | `design.md` §Rules and the glossary's *cache* now describe the downloader's cache of coded bytes, view frames included |
| 4 | *(closed 2026-12-06: `design.md` marks the rule decided and not built)* `design.md` §Rules: "at most K frames dispatched and unacked (credits)" | no credit count in the code: two outstanding a decoder (`perDecoder`), the slot freed at the decoder's `done`; the store's ack only ends the downloader's record |
| 5 | `server.rs` line 1: "No server-side ask queue" | the planner keeps up to `ASKS_AHEAD` = 8 asks in hand (`planner.rs`); the line means no reordering queue (`reject-server-ordering.md`) and should say so |
| 6 | *(closed 2026-12-22: `end_session` retired, refused by name)* WIRE §FoD messages lists `end_session` as a client message | WIRE's own text says no client sends it; the server still handles it |
| 7 | *(closed 2026-12-25: one session, the exact frames entries `N..` from the exact file `?exact=` names)* §The product: "a frame comes whole from its exact HTJ2K series" reads as one service | two sessions, one per series, until then |
| 8 | *(corrected 2026-12-06)* §The viewer: "frames stay in memory on the page by default" | and the want stops at the 256 MiB window (`controller.js` `want`), so a larger series is never whole in the tab's memory; since PR 458 a frame let go is read from the cache |

## The product

For cine-like series (one consecutive dimension; breast first), every reader sees the series' optimal-quality AV1
view, and a frame comes whole from its exact HTJ2K series, bit for bit, when the reader asks for Lossless. This is
the official approach agreed as the main candidate; it is not yet a final product decision. HTJ2K
alone is served in any case (it is the exact series) and is also a measurement arm; the optimal-quality view alone
is a measurement arm only. What series that are not cine-like get is not stated yet.

**Phones first, computers second** (the owner, 2026-12-24): a design is judged on a phone first, and the iPhone may
be the most common one (*not confirmed*). The direction under study, open until the owner closes it: the network part
native in an app, our page kept for everything else (its asking, its decoders, its paint), and no product for a reader
who has only a browser. Pages written before 2026-12-24 that put computers first are corrected where they said it.

The client's design: [`client/design.md`](client/design.md).

## The client above the transport

How a page gets frames: one **downloader** worker owns the session, every frame's record and the
queue; **decoders** turn codestreams into pixels and hand them straight to the **consumer** on the
page. Below it the transport is a seam — TypeScript, WASM or WebSocket — whose surface is
[`CLIENTS.md`](CLIENTS.md); the bytes are [`WIRE.md`](WIRE.md). What each part is for, what was
measured and chosen, and what is open.

**Status.** Built in `client/transport/` and `client/decode/` ([`client/README.md`](../client/README.md)); the lab's only client since 2026-10-03, when the harness's
own page path was removed after the container campaign's last run on it (§The container campaign). `lab/harness/index.html` is its self-check,
`lab/harness/cell.html` runs lab cells over it. Since 2026-10-09 the product has a page on it: the viewer,
`client/viewer/`, served at `/` (§The viewer). Figures are a container's unless they say otherwise; none is a phone
([`rig-limits.md`](rig-limits.md) §7).

## Why a downloader

A consumer built from the raw transport surface ends up with two orchestrators — one on the page,
one in a download worker. Measured per frame of a fill before the downloader: **four messages**, the
pixels crossing **two** threads (decoder → download worker → page); the page **asking for each frame**
of a fill it already asked for, so a decoded frame waits for the ask; a **waiter per frame** for frames
that arrive in order anyway; the compressed bytes sent back to the page **only to be counted**; sign
extension and the range scan **on the main thread**; and, while a fast fill lands, a paint of a frame
already cached **waiting several hundred milliseconds** behind it.

A receive loop on the main thread cannot read while that thread is busy, and a viewer keeps it busy
— a boot, or its own work mid-fill, holds it 200–300 ms at a time, a stall once blamed on the
transport. **A worker removes renderer-side contention only**: the hop to the browser's network process
and the per-datagram receive cost stay ([`rig-limits.md`](rig-limits.md) §1).

## The shape

```
PAGE / VIEW WORKER                     DOWNLOADER (worker)                    DECODERS (N)
page: new Worker, link, start, dial ─► config, dial, hold the session
consumer ── want / ask / ack ────────► per-frame state; runs pushed by session
                                        queue: asks, then fill ── compressed ─►  one decoder object each
                                                               ◄──── done ─────  sign extension, range
         ◄──────────── pixels (transferred), info, range, stamps ─────────────  written once
  asked frames: taken at once
  fill frames: taken at background priority
```

**Data takes the shortest path; control has one owner.** Pixels go from the decoder straight to the
consumer over a port the downloader hands out. Every decision — what to fetch, which decoder, what
to drop — is the downloader's; the consumer never talks to a decoder. **No proxy layer**: the worker
boundary is the API, and `stats()` is async because it cannot be truthful and synchronous across it.

* **Move, never copy; get the pixels out of the decoder's heap.** A cloned 8 MB frame costs the page
  80× a transferred one (§What a thread hop costs); a WASM heap never shrinks, so pixels kept in it
  cost 517 MB against 108 MB copied out for 87 frames ([`decode/README.md`](decode/README.md)
  §Retention, measured).
* **First-free dispatch**: round-robin idles a decoder behind a slow neighbour, which matters when
  decode times are uneven — the device case ([`decode/README.md`](decode/README.md) §Dispatch:
  first-free against round-robin).
* **Dial early, stay alive, notice death**: the session opens when the user picks a series and is used
  when the viewer mounts, minutes later; only the server can keep a browser's session open
  ([`adr/transport-idle-sessions.md`](adr/transport-idle-sessions.md)).
* **A cache and a paint sink** — the viewer paints from frames filled ahead of it. The paint sink
  is built ([`../client/paint/`](../client/paint/README.md), §Paint); **the cache is the downloader's**, coded bytes a
  file a frame in OPFS, on by default since 2026-12-01 ([`client/evidence/cache-plan.md`](client/evidence/cache-plan.md) §11).

## Messages

Every message both ways, from the code at `claude/api-v0-d1` (`downloader.js` `command` and `toConsumer`, `consumer.js`,
`decoder.js`, `view.js`, `view-worker.js`); *who sends it in the product* names the sender. Corrected 2026-12-09: `fill`,
`cancel`, their `cancelled` reply and the generation every message carried are deleted (`docs/design/api-v0.md` §3, D1),
leaving 10 in and 11 out; the 2026-12-06 table listed 12 + 12.

| to the downloader | fields | who sends it in the product |
| --- | --- | --- |
| `link` | a `MessagePort`: the consumer's messages come on it from now on, and its replies go back on it | the page (`View.dial`), port 1 to the downloader, port 2 to the view worker |
| `start` | config, and optionally `want`: the first want, all of it decoded (the start option `decodeFirst` removed 2026-12-25) | the page (`View.dial`, the first want riding it) |
| `dial` | url, cert hash | the same |
| `want` | frame indices in the order wanted, `decodeFirst`; replaces the last want | the view's store (`FrameStore.want`, `link`) |
| `ask` | one frame index, `N + i` for slice i's exact frame | the controller (`#fetchExact`) |
| `exact` | `from` (N), the exact decoder, the exact series' digests | the view worker (`exactOnView`), once the pair's check passed |
| `ack` | index: the record is forgotten | the view worker's client, once the store holds the frame (`heldAcks`), or at once |
| `check` | — : look at the session now | the view worker's client, on the page's `pageshow`, `freeze`, `resume` and visible `visibilitychange` |
| `telemetry` | — | the view worker's client, for `?telemetry=1` and the visit report |
| `undelivered` | the decoder's id: a frame from it could not be read | the view worker's client, on the pixel port's `messageerror` |
| `close` | — | the view worker's client, on `View.close` |

| to the consumer | fields | when |
| --- | --- | --- |
| `started` | — | the first dial is done: `connect` resolves |
| `pixel-port` | a `MessagePort`, the decoder's id | each decoder spawned: its frames come on that port |
| `frame` (from a decoder, on its pixel port) | index, pixels (an `ArrayBuffer`, transferred), width, height, bits, components, signed, min, max, byte count, route, refusal, exact, reason, mismatchOn, wire bytes, stamps | each frame decoded |
| `frame` (from the downloader) | index, the coded bytes as `pixels`, wire bytes, stamps | only under `decode: false`, a lab's |
| `failed` | index (−1: the start or the series), reason, `lost` | a frame refused, failed, or lost with the session |
| `kept` | the indices the cache holds | once the cache is open, before the first want |
| `cached` | index, `ahead`, `kept`, `waitingPeak` | each frame written to the cache |
| `uncached` | index | a kept frame whose read or decode failed: it goes to the wire |
| `telemetry` | the session's counters (`link`), `arrivals`, `resumedAt` (epoch ms of each resume) | the answer to `telemetry` |
| `closed` | — : the consumer names the reason | the answer to `close` |

Between the page and the view worker (`view.js`, `view-worker.js` `INTENTS` and `CALLS`): **intents**, posted and
not answered, `start {canvas, meta, decode, keepMs, size}` (a data usage preset's two numbers, `client/view/presets.js`), `show {i}`, `exact`, `display`, `size`, `play {fps,
t0, source}`, `pause`, `trigger` (forwarded to the downloader as `check`), and a lab's `tick`; **calls**, answered
by id, `connect`, `exactOnView`, `repaint`, `telemetry`, `strip`, `close`, and a lab's `ledger`, `cine`,
`check`; **events**, `renderer`, `progress`, `shown`, `withheld`, `waiting`, `failed {scope}`.

Stamps are epoch milliseconds (`timeOrigin + now`; each context has its own `timeOrigin`), converted
once by the consumer: ask, first byte, last byte, dispatched, decode start, decode end, and
`decoder`, the index of the decoder it went to. `wire bytes` is the codestream length the envelope
declared, beside the decoded byte count; a consumer reporting traffic quotes that one
(`client/README.md` §What a frame reports).

**A frame's identity is its index.** A downloader serves one request for its life: the view's wants go to
one and the exact frame's asks to another, and neither is cancelled. *Corrected in place 2026-12-06, merged
2026-12-09:* `fill` and `cancel` had no caller in the product, and with `cancel` went the generation
it stepped, which every record, decode, decoder reply and delivery carried so that a frame decoded for a
cancelled request never reached the consumer under the new one's index. The generation had also dropped
the downloader's index −1 failure after the start (the last decoder lost), which carried none; the consumer
drops it by its index.

**`start` and `dial` are two messages**, so the decoders boot and the opening want is recorded before
the page has the URL. **It buys no round trip** — 14.51 against 14.57 to the first frame of a fill,
inside the ±0.2 variants wander ([`../lab/page-open/README.md`](../lab/page-open/README.md) §The first
byte on a fill), because the preload already warms the worker graph — and costs nothing. A device
whose worker boot is slower than its dial would decide it.

### Messages posted before anyone listens

Every message the client posts before its receiver listens is queued by the platform, not dropped,
so none needs a handshake:

| site | posted before | why it is safe |
| --- | --- | --- |
| consumer → downloader: `start`, `dial` | the worker's script has run | HTML, *run a worker*: the worker's implicit port queue is enabled only after its script runs, and `downloader.js` sets `onmessage` at top level |
| downloader → decoder: `init`, the first `decode` | the same, for each decoder | the same clause; `decoder.js` sets `onmessage` at top level |
| decoder → consumer, on the pixel port | the consumer has the port | HTML, *message ports*: a port's queue starts disabled, its messages move with it on transfer, and setting `onmessage` starts it — **`addEventListener` would not** |
| downloader / decoder → their `Worker` objects | — | the owner sets `onmessage` in the task that created the worker |

The one pattern that does lose messages — a `BroadcastChannel` a worker constructs and the page posts
to at once — is used only by the contract fakes, which wait for `listening`. **Measured**
([`../lab/early-messages/run.mjs`](https://github.com/dary-dc/wt-pacs/blob/e0dd6d4fbcba596f78ea97c604422b2615970308/lab/early-messages/run.mjs), driverless Chromium 141, 5 × 1 000
opens a variant, rotated): the downloader path lost **0 of 5 000**, the harness's worker **0 of 5 000**,
the `BroadcastChannel` control **103 of 5 000**. Exposed on purpose, each site was caught: the pixel
port on `addEventListener` lost 100 of 100, either worker's `onmessage` set 50 ms late 20 of 20.

## The downloader

* **Started by the page at load**, before anything else runs. The page fetches the config — its
  shape is the deployment's — and may hand `connect` a *promise* for the URL. The downloader dials
  and holds the session; holding it open is the server's keep-alive.
* **One record per frame:** on the wire, queued for a decoder, decoding. An ask for a frame already
  in hand moves it up the decode queue instead of asking the wire again.
* **One queue, two priorities.** Asks before fill frames. Dispatch never leaves a decoder idle: up to
  `perDecoder` (2) outstanding each, to the decoder with the fewest.
* **Fills are pushed by the session** ([`CLIENTS.md`](CLIENTS.md) §Fills are pushed), `stream_frames`
  on the wire, one contiguous run of what is still wanted at a time. Not a `request_frames` batch,
  which left the wire on 2026-10-03 (`202644d`): the server served it as one ask per index in order,
  so an ask behind a 200-frame batch waited for all 200, where a `stream_frames` fill is dropped the
  moment an ask is in hand. **An ask ends a
  running fill with no saved position** ([`WIRE.md`](WIRE.md) §An ask during a fill), so once the asked
  frame's 8-byte envelope head lands the downloader re-issues what is not yet delivered as a new run
  ([`transport/link-conditions.md`](transport/link-conditions.md) §Re-measured, *ASKTHENFILL*). That is a patch, not the
  design: an ask and a fill compete for one stream, and the client rebuilds the fill the server dropped. The
  candidate that removes the competition, one server queue where an ask moves its frame to the front, is queue
  row 249. An ask for a frame the fill still owes goes to the wire, where the
  server serves it next, and the ask then owns that frame: a refusal that fails the rest of the run
  spares it.
* **A want** (the view worker's store, [`docs/client/evidence/frame-store-owner.md`](client/evidence/frame-store-owner.md) §3, *Built*) is an ordered list that
  replaces the last one and changes nothing else: what is owed stays owed. Its head goes out
  as one run where it ascends `askDepth` (4) frames or more with nothing else owed, otherwise as up to `askDepth`
  asks, topped up as each lands. A want whose head a running run does not serve next ends the run with the head's
  ask; the run's frames not yet here are asked again once an ask lands behind it. In groups of G > 1 a want is widened
  to whole groups, each **from its keyframe unless a decoder takes the group on from its first wanted frame** (a
  decoder is due it next, or it or its predecessor is in hand: read from the cache, queued or decoding; one on the wire is not, an ask ending its run): before 2026-12-01 a want that moved into a group still on the wire widened it back to its
  keyframe, whose acknowledged frames counted as unsent, so the run ended and the group crossed again from its
  keyframe, and the re-sent keyframe could take the decoder the group's next frame needed, which then failed by name
  ("frame N of its group did not decode"); until 2026-12-02 a group whose first wanted frame was itself still decoding
  was widened the same way, and its acknowledged frames crossed again. A run's end issues the next run once, when
  the run's last owed frame lands, not its frame `to`: a run's frames land in any order, a uni stream each, and a run from
  a frame still in flight sends it twice (2026-12-23, an LTE stand-in). Arriving at that frame may already have
  issued it, and a second identical `stream_frames` would end the first and send its head twice
  (WINDOW-REFETCH-DIAGNOSIS, `window.test.mjs` *a group in flight when the want moves*).
* **What to want** — fill a series whole or hold a window around the reader, chosen by the series' decoded size
  against the device's memory — is proposed, theory only, in [`adr/asking-policy.md`](adr/asking-policy.md).
* **Closure**: a session that dies is resumed (§Session survival); a command after a closure re-dials.
* **Memory.** The wire buffer is a ring of `decoders × perDecoder + 2`: **−19.2 MB of renderer peak on
  an 87-frame 16-bit fill, 8 of 8 rounds**, the fill's clock unmoved ([`decode/README.md`](decode/README.md)
  §The wire buffer ring). **The reader pause is proposed, not built**: past a bound of queued
  compressed bytes, stop reading and let QUIC flow control stop the server — no server cap, no new
  message. Until then the compressed queue grows with the series whenever the decoders fall behind the
  wire (read from the code). It replaces a fill window that was never built, whose reason — a waiter
  per frame — pushed fills removed.

**The wire may run ahead of the decoders; dispatch may not.** The guard is at the top of `pump()`, so
frames that land before a decoder is up wait with their bytes; gating the fill on the decoders would
delay it, and no guard loses the frame. The dial is memoised so `start` carrying a want and a command
behind it share one handshake, and only `connect()` issues the first run (a second issue put the same
range on the wire twice). **The dial and the decoders start together**: start-to-dialled **58 →
52 ms** on the TS client and **70 → 57 ms** on the WASM one, loopback, 4 interleaved rounds — the floor;
on a real link the saving is a whole handshake.

**Two defects on the re-dial path, fixed 2026-10-06 (the client state-machine review, queue row CLIENT).**
A resumption dials with the owed run in its URL, so a `cancel` that lands while that dial is open could not take the run back:
the new session now ends that stream once it opens. And `close()` during a re-dial let `resume()`
adopt the new session and ask the owed work on it: a dial that opens after `close` is closed, and
`resume()` stops. The ask and fill handlers' generation check after `await live()` was already
right. Each is reproduced by a dispatch clause that failed before the fix. *Corrected 2026-12-06:* the first, and
its clause, went with `cancel`; *2026-12-09:* the generation check too, with the generation (§Messages).

**A frame lost silently in Firefox, fixed 2026-10-11 (queue row FFPORTGC).** Firefox keeps a message that carries a
`SharedArrayBuffer` in a process-wide table under the sending port's uuid, a transferred port keeps that uuid, and when
any `MessagePort` object with it is destroyed every message stored under it is deleted
(`dom/messagechannel/MessagePort.cpp`, `~MessagePort → CloseForced → ForgetPort`). `spawn()` transferred each decoder's
`port1` and kept nothing, so once the downloader's collector took that neutered object, the frames then in flight to
the page were deleted: the page got a `messageerror` it has no handler for, the decoder had already posted `done`, and
the frame never arrived, with no failure. The record now holds `port1` for the decoder's life;
`downloader.test.mjs` collects garbage and finds 0 of 3 ports alive without the line, 3 of 3 with it. In Firefox
157.0.1 headless ([`../lab/ffportgc`](https://github.com/dary-dc/wt-pacs/blob/e0dd6d4fbcba596f78ea97c604422b2615970308/lab/ffportgc/README.md), a 1024² 16-bit HTJ2K series through the real server
and decoders, visits alternating): with the decoders spawned as the queue grows (`followQueue`, since removed), **2 of 17 fills lost
one frame each before (frames 24 and 28, of 240 and 1 200), 0 of 14 after**; with the whole pool spawned at the start,
0 of 11 before, 0 of 8 after, since its ports are collected before any frame is in flight. Every delivered frame was
exact. Rare here, but silent; the reference implementation lost 5–31 of 237 frames in 7/7 Firefox fills.

**Three silent losses, closed 2026-10-11 (queue row FRAMELOSS).** *Corrected in place:* this paragraph read "three
ways a frame can still go missing without a failure (read from the code, none fixed)": the page's pixel port had no
`onmessageerror`, so an unreadable message was dropped with no index; a decoder worker had no `onerror`, so a crash
left its frames `decoding` and its slots taken for good; and no deadline covered a decode, so one that never returned
held its frame, and the frame queued behind it on that decoder, for ever. Now:

* **A decoded frame is forgotten only on the page's ack.** `consumer.js` posts `ack` with the index on
  the control channel for every exact frame it is handed (never a preview); the downloader deletes the record then,
  not on the decoder's `done`, so a late `done` cannot delete a newer record of the same index either.
* **A lost decoder is replaced.** Its worker's `error` or `messageerror`, no answer for `decodeMs` while it owes a
  frame, or the page's `undelivered` (a `messageerror` on its pixel port names no frame, so the page sends that
  decoder's id) each terminate the decoder; a fresh one takes its slot and is dispatched to once it is `ready`, and
  every frame the old one held unacknowledged is asked of the wire again — its coded bytes went with the worker — as
  an ask, which ends a running fill like any other ([`WIRE.md`](WIRE.md) §An ask during a fill).
* **`decodeMs` is 10 s, one constant in `deadlines`.** It restarts at each answer, so it covers one decode and the
  check's second one: the slowest decode measured here is 355 ms a frame (the mammogram at 4× CPU, `decode/README.md`
  §Encoder settings), ~28× under it; a phone's is not measured. `survival: false` leaves it on.
* **Lost twice, a frame fails by name** through `failed` (`ATTEMPTS`): an asked frame's waiter rejects, a fill frame
  reaches `onError`. A frame that shared the lost decoder both times fails with it. With `groupLength` above 1 a lost
  frame whose keyframe the page already has fails by name as orphaned; it is not recovered.
  *Corrected 2026-10-16 (row 275):* one the page already had failed too — `onFrame`, then `onError` — when its decoder
  was lost before the page's ack came back, so the downloader asked it again and lost it again. The downloader cannot
  know, so the page drops a failure of a frame it was handed since it last filled it (`downloader.test.mjs` and
  `consumer.test.mjs` *aDeliveredFrameIsNotFailed*; both fail without it). That rests on the frame reaching the page
  before its failure, a wire round trip and a decoder's start later: not guaranteed by the platform, not measured.
* **What it allows:** a frame whose first delivery arrives after its re-ask may reach the page twice, the same pixels.

Each path has a test that fails without its fix: `downloader.test.mjs` (a crash, an unread delivery, a hang, lost
twice), `consumer.test.mjs` (the ack, the report) and three dispatch-rig clauses through real workers in Chromium 141
and Firefox 157.0.1 (`run_firefox.sh dispatch`), 3/3 in each of three runs per engine. Mutants: no `onerror` → the
crash checks fail (Node and both engines); records deleted on `done` → the unread-delivery check fails; no `arm` on
dispatch → the hang check fails (Node; the rig's hang still fires off the first frame's `done`); no attempt cap → the
lost-twice check fails (Node and both engines); `undelivered` ignored → its check fails; the page's ack removed or sent
for a preview, or its `onmessageerror` removed → `consumer.test.mjs` fails. **Row 145's fault bench, re-run** (both
engines × HTJ2K, dav1d-WASM, WebCodecs, 30 visits; [`../lab/faultbench`](../lab/faultbench/README.md)): every *hang*
cell, frame 2 never arriving with no failure before, now **fails by name** after two deadlines ("decoder 0 answered
nothing in 10000 ms (lost 2 times)"), and frame 5, queued behind it and lost with it before, **arrives exact**; the 24
other cells read as before, controls 6/6 exact. **The ack costs no fill** ([`../lab/frameloss`](https://github.com/dary-dc/wt-pacs/blob/e0dd6d4fbcba596f78ea97c604422b2615970308/lab/frameloss/README.md)): the
240-frame 1024² 16-bit series of row FFPORTGC through the real server on loopback, `downloader.js` and `consumer.js`
today against `dc1524d7^` and nothing else different (TS transport, 3 decoders at start, `perDecoder` 2, OpenJPH WASM,
server `cubic-restart` at quinn's default window), 10 rounds interleaved: last frame **2 671 [2 276–2 871] ms with the
ack against 2 605 [2 464–2 872]** in Chromium 141, paired ratio 0.985 [0.898–1.159], slower in 5 of 10; **3 555
[3 369–3 771] against 3 488 [3 357–3 732]** in Firefox 157.0.1, 1.022 [0.958–1.080], slower in 7 of 10. A tie within
the spread; 9 600/9 600 frames exact. The 4-core container is decode-bound here, so nothing past it is claimed.

**The states are as few as the behaviour allows.** A downloader serves one request for its life, so the
session's `epoch` is the only counter: it fences a dead session's callbacks, and a resume keeps the
records (§Re-dial and re-issue). `resuming` is the whole resumption, re-dials and waits between them; `dialling`
is one handshake, shared by whoever needs a session: a command that awaited only `dialling` dials
beside a resumption sleeping between tries (a clause holds it). The record keeps four states, each
read: `wire` is what a resume owes, `reading` a frame being read from the downloader's cache (owed to no session, so
never asked; added 2026-12-01, [`client/evidence/cache-plan.md`](client/evidence/cache-plan.md) §11.6), `queued` what
dispatch may take, `decoding` neither, until the page's ack. What the
sweep found dead — the record's generation, two guards in `promote()` — is removed; every decision
left is held by a test (`client/README.md` §Every decision is held by a test).
*The fill's time is unchanged* — the HTJ2K frames through this downloader against the one before
`8fc44e8` (the variant `lab/av1/delivery/total-time/downloader_variant.sh` adds), the rest of the client the same, the real
server behind the relay, headless Chromium, 10 rounds interleaved, 10 of 160 visits `VOID` dropped,
n = 7–10 a cell: every frame on the page after / before **0.99–1.00** on the fluoroscopy (18 × 768²)
and the 10-bit tomosynthesis (24 × 678×1727) at 20 and 50 Mbit, 1× and 4× (fluoroscopy at 50 Mbit
and 1×, 1 722 [1 715–1 730] against 1 724 [1 715–1 733] ms), slower in 29 of 71 paired rounds;
3 360/3 360 frames exact. The code moved is off the fill's steady path, so no gain was expected.

### An open page follows a server restart (row 271)

*Built 2026-10-17 (queue row 271, RESTARTPIN; [`merge-readiness.md`](merge-readiness.md) §Third round, T6), on the
owner's yes to the proposal written 2026-10-16 at `eda3ba83`; row 270 is not on this branch.*

**What broke.** The image mints a certificate at every start (`deploy/server-start.sh`): on `compose restart`, on an
upgrade, and at the timed exit every `RESTART_AFTER`. The downloader kept the pair the page gave it, and every later
dial — a resumption, a command after a closure (`live`), a recycle — pinned that hash and failed its handshake. A
page mid-fill lost every frame it still wanted ("could not be re-dialled"); an on-demand page failed by name every step
to a frame it did not hold. A filled page keeps what it holds; a `/supplied` certificate has no hash and is not affected.

**What changed.**

* `DownloaderClient.connect` takes `transportFile`, the transport file's URL: a string, so it survives the structured
  clone every option goes through.
* Every dial but the page's first reads it again, in `openSession` before `TransportSession.connect`, with
  `cache: "no-store"` (fresh on any host, though the image already sends JSON `no-cache`) and
  `AbortSignal.timeout(dialMs)`. Its `wt_url` and `cert_sha256` replace the pair. A file that cannot be read, or
  answers other than 2xx, keeps the pair: that dial fails as before and the next try, `redialMs` later, reads again.
  That is the restart window itself — the file is gone while the new server mints, and before that it still names
  the old certificate.
* The viewer passes `new URL("/wt/dev-transport.json", location).href` — absolute, since a worker resolves a relative
  URL against its own script — unless the lab named `?wt=`, whose pair stays pinned.

Nothing else moved: `tries`, `redialMs`, `dialMs` and the epoch are as §Re-dial and re-issue says. The cost is one
same-origin GET per re-dial; the only re-dial a healthy session makes is at a change to a new network (*corrected 2026-12-26*: was "a recycle, whose old
session still delivers meanwhile"; the recycle is gone, §Recycling before the stall). Not measured.

**Each client.** The read is the downloader's, above the seam, so neither product client changed: both take the pair
per `connect` and pin it on that dial alone, which [`CLIENTS.md`](CLIENTS.md) §The seam now requires as its fourth
clause, *a dial pins what it is given*. The WebSocket ignores the hash and follows a changed URL. A `client` field in
the file (row 263's WASMSELECT, not built) would not be followed mid-page: the module is imported once per worker.

**Why the file, and not the page.** The downloader is a worker: it cannot call into the page, and a callback option
does not survive the clone. Asking would be a new message pair answered by a main thread that may be frozen, and the
page would answer by fetching this same file — already the deployment's one statement of where the server is and what
it pins, written whole after the certificate, same-origin under `connect-src 'self'`. *Dropped:* keeping the
certificate across `compose restart` in a volume, which covers the manual restart and the upgrade but not the timed
exit, which must mint.

**Held by.** `aRedialAfterTheHashChangedConnects` (`dispatch-rig.ts`): the fake refuses a dial pinning any hash but
the one it is told, as a browser's handshake does, and answers the worker's fetch of the transport file. A fill owed
across a restart to a new URL and hash finishes on the first re-dial; with the file answering 404 at the first read,
on the second; a step on demand after a closed idle session is served. It is a transport clause, so it runs over both
clients (`dispatch` and `dispatch-wasm`, 7/7 each). `anEmptyHashDialsUnpinned` gains a second `connect` on another
hash, pinned to its own (`node client/contract/run.mjs`, both clients). Mutants: the read skipped → every owed frame
fails by name ("could not be re-dialled") and the step fails "dial refused", 0/7 over each client; the file read on
alternate dials only → the 404 case connects a re-dial late; a session that keeps its first hash, TypeScript or WASM →
the session clause fails on that client, and the rig clause 0/7. `no-store` and the read's deadline are out of the
fake's reach and are said, not tested.

**Shown on the image.** `client/viewer/check.mjs --url … --restart CMD`, Chromium: the page opened with
`?preset=on-demand` alone (`--fill 0` and `?fill=0` when shown; renamed 2026-12-22), `received 1, exact 1` awaited; then CMD (`compose restart server`, then the server's log followed
until its `transport=` line); then `ArrowRight`, requiring `received 2, exact 2` and no `error:` within 20 s. On the
same server image, a three-frame 16-bit HTJ2K series (the contract's frame, as `run_check.sh` makes it), the
certificate's hash changed across each restart:

| web image | after the restart |
| --- | --- |
| the branch before the change | **fails by name**: `received 1, exact 1 … error: frame 1: frame 1 unavailable: the session was lost and could not be re-dialled` |
| built | `received 2, exact 2, not exact 0` and no error |

One run each. The build needed this host's limits and proxy: `MEMLOCK` 8 MiB and `NOFILE` 20 000 (the sandbox's hard
limits), the ports moved off 8765/4433, and apt pointed at HTTPS through the build CA in a scratch copy of the
`Containerfile`; nothing in the images' contents differs. A fill across a restart is dialled for until the server is back,
one dial every `redialMs` if each stale dial is refused at once (*changed 2026-12-26*: it rode `tries` × `redialMs`, about 6 s).

### The first fill

**It rides with `start`**: `connect(url, hash, { want })` puts the first want in the `start` message, so
the downloader has it before it dials. Otherwise the page posts `want` after `started`, and a main
thread inside a long boot task cannot post it until the task ends.

Measured with the `fill` command the want replaced, which rode `start` the same way ([`../lab/fill-at-start/`](https://github.com/dary-dc/wt-pacs/blob/e0dd6d4fbcba596f78ea97c604422b2615970308/lab/fill-at-start/README.md), 8 cores, 20 frames of ~51 KB,
decode off, one fresh page and session per variant, **12 rounds**, order reversed on odd rounds). Median
[min … max] from `connect()`. Over a **50 ms round trip, the main thread held 300 ms from 25 ms in**
— the worker alive and dialling, which is a viewer's ordering:

| | page posts `fill` after `started` | `fill` in `start` | better |
| --- | --- | --- | --- |
| the downloader has the fill (ms) | 327 [327 … 327] | **19 [17 … 24]** | 12/12 |
| first frame received (ms) | 486 [484 … 487] | **335 [331 … 339]** | 12/12 |
| all 20 frames received (ms) | 748 [744 … 754] | **599 [593 … 605]** | 12/12 |

**With the main thread free it is a tie** (all frames 609 → 609 ms, 5/12): nothing goes on the wire
before the handshake. **A main thread blocked in `connect()`'s own task takes the worker with it**
(905 → 906 ms, 5/12): in Chrome 148 a dedicated worker does not start while the main thread is
blocked. So it pays only where the worker was alive when the long task began.

**What a reader needs first is asked, not filled.** The fill is a set, served as contiguous runs from
its lowest index, so its order cannot carry priority; asks can, and are served first. Asking the middle
five slices of a tomosynthesis volume and then posting the whole fill brought them on screen in **0.30–0.52**
of the sequential fill's time on 5–50 Mbit at 1× and 4×, and a four-view mammogram's MLO pair in
**0.47–0.77**; the whole fill paid **two round trips** (+72–113 ms over 40 ms, +0.4–4 %), HTJ2K and AV1
alike, 19 032/19 032 frames exact
([`av1/README.md`](av1/README.md) §The order frames are asked in).

### Asking for a stack: what viewers do

*A survey, 2026-10-28: read from source, standards and papers, **nothing here measured in this lab**.* The fill and
the ask above are the two extremes; a reading viewer sits between them. Below is what existing viewers ask next, and
what published sources say a reader does and needs. Source pins: Cornerstone3D `37d135dd`, OHIF Viewers `b9edaed5`,
Weasis `32fef333`, all as cloned on 2026-10-28; DICOM 2026d; IHE RAD TF-2 Rev 23.0 (2025-08-08).

**What viewers ask next**

| source | what is asked next, in what order | how far ahead | against the frame on screen |
| --- | --- | --- | --- |
| Cornerstone3D `stackPrefetch` (`packages/tools/src/utilities/stackPrefetch/stackPrefetch.ts`) | the whole stack, alternating below and above the current frame: `// Prefetch images around the current image (before and after)` (:150), then `lowerIndex--` and `higherIndex++` in turn (:175–185); rebuilt 10 ms after each new frame (:42, :224–238) | `maxImagesToPrefetch: Infinity` (:31) | `RequestType.Prefetch`, priority 0 (`stackPrefetchUtils.ts`:5–6); the frame shown is asked as `RequestType.Interaction`, priority −5 (`packages/core/src/RenderingEngine/StackViewport.ts`:2311–2312) |
| Cornerstone3D `stackContextPrefetch` (`…/stackPrefetch/stackContextPrefetch.ts`), what OHIF enables on every stack (`extensions/cornerstone/src/services/ViewportService/CornerstoneViewportService.ts`:994) | after a jump: `Fetch the next/previous 2 images` (:54); while stepping by one: `Prefetch additional images in the direction of navigation, up to 100` (:56), the next frames before the previous (:358–363); a step larger than 2 resets it (:328–331) | `minBefore: 2, maxAfter: 2, directionExtraImages: 10` (:31–34), growing by 10 a step to 100 (:324–326); once that completes, `Fetch up to 1/4 of the cache size images near the current image` (:59), split by position in the stack (:334–336) | as above; asks not yet sent are dropped on each move (`preserveExistingPool: false`, :35, :183–185) |
| Cornerstone3D request pool (`packages/core/src/requestPool/requestPoolManager.ts`, `packages/core/src/enums/RequestType.ts`) | four classes, `Interaction` (`Highest priority for loading`), `Thumbnail`, `Prefetch`, `Compute` (RequestType.ts:6–14); within a class, lower number first (:174–175) | in flight per class `Interaction: 6, Thumbnail: 6, Prefetch: 5` (:120–122); raised to 1000 each for image loads (`imageLoadPoolManager.ts`:36–38) and 200 each for retrieval (`imageRetrievalPoolManager.ts`:14–22) | each class is sent up to its own cap on every pass (:286–297): an interaction goes first in the client's queue but does not stop a prefetch already sent |
| Cornerstone3D interleaved volume load (`packages/core/src/loaders/configuration/interleavedRetrieve.ts`) | `Retrieve middle image, first, last` (:22), then every 4th frame at four offsets (:23–27, :40–90) | the whole volume | `RequestType.Thumbnail` at priorities 5–11 (:36–37 …); its neighbour copies shown in place of missing frames (:5–15) are a preview, out of scope here |
| Cornerstone3D cine (`packages/tools/src/utilities/cine/playClip.ts`) | the next frame at the clip's rate: `defaults to 30 if not specified` (:36), or the Frame Time Vector (:120–126) | no look-ahead of its own; the stack prefetch above runs beside it | `A CINE frame is attempted every 1 / fps seconds`; `The default is 30 tries, or 1.25 seconds at 24 fps` (`packages/tools/src/types/CINETypes.ts`:15–16) of waiting for a frame not yet rendered, then it moves on (playClip.ts:406–415) |
| OHIF v3 study prefetcher (`platform/core/src/services/StudyPrefetcherService/StudyPrefetcherService.ts`) | other series of the study, `closest`, `downward` or `upward` from the active one in the series list (:386–390) | `displaySetsCount: 1`, `maxNumPrefetchRequests: 10`, `order: downward`, `enabled: false` in the code (:112–131); the docs say 2 and `closest` (`platform/docs/docs/configuration/configurationFiles.md`:272–290) | starts only when the series on screen are loaded (`_areActiveDisplaySetsLoaded`, :589–592); `RequestType.Prefetch` (`extensions/cornerstone/src/initStudyPrefetcherService.ts`:6) |
| Weasis (`weasis-dicom/weasis-dicom-explorer/…/wado/SeriesDownloadManager.java`) | in a series: `// Download endpoints and middle first`, then a `// Binary search pattern for remaining positions` (:256–266) | the whole series, `download.concurrent.series.images` 4 at a time (`ManifestModelBuilder.java`:335); 3 series at a time (`DownloadManager.java`:82–83) | series, not frames: focusing a series' thumbnail moves it to the front of the queue (`SeriesThumbnail.java`:324) and cancels a running series to make room (`LoadSeries.java`:573–590) |
| Weasis cine (`weasis-dicom/weasis-dicom-viewer2d/…/EventManager.java`) | the speed is the series' Cine Rate when it has a Frame Time Vector (:349–354) | — | — |
| dcm4chee-arc-light | no stack viewer of its own found: display is handed to "an image-aware system like an Image Display (PACS)" by IHE Invoke Image Display, Weasis in the example ([wiki](https://github.com/dcm4che/dcm4chee-arc-light/wiki/Invoke-Image-Display/Integration-with-3rd-Party-Softwares)) | — | — |
| DICOMweb, [PS3.18 2026d §10.1.1](https://dicom.nema.org/medical/dicom/current/output/html/part18.html) | a frame retrieve names `{frames}`, "a comma-separated list of Frame numbers, in ascending order" | one request names any set of frames | the standard states no priority and no order other than ascending: a client that wants an order sends separate requests |

No viewer surveyed uses scroll velocity. The nearest is `stackContextPrefetch`, which counts consecutive single
steps in one direction.

**What readers do and need, by modality**

| modality | source | what it states |
| --- | --- | --- |
| CT/MR stack | Diaz et al., Med Phys 2015;42(6):2925, lung CT, 3 radiologists ([abstract only](https://pubmed.ncbi.nlm.nih.gov/26127046/)) | "The scrolling speed … at the moment the signal was detected was measured at 25-30 fps"; the radiologists had "a subjective estimate of 5 frames per second (fps)". The only measured slices/s found |
| CT/MR stack | Drew et al., J Vision 2013;13(10):3 ([full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC3736761)) | "Drillers restrict eye movements to a small region of the lung while quickly scrolling through depth"; scanners "search an entire level of the lung before moving on to the next level in depth". No slices/s, no count of passes |
| CT/MR stack | Beard et al., J Digit Imaging 1994;7(4):189 ([abstract only](https://pubmed.ncbi.nlm.nih.gov/7858015/)) | "Adjacent eye movements (+/- 1 image in sequence) averaged 0.54 seconds" |
| cine MR | SCMR standardized protocols 2020 ([full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC7038611/)) | "Temporal resolution ≤45 ms between phases to optimize evaluation of wall motion" |
| DBT | Aizenman et al., J Med Imaging 2017;4(4):045501 ([full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC5658515)) | readers "scrolled through 3.8 image slices during a single fixation"; "sawtooth plots as the observer moves back and forth through the stack multiple times". No slices/s |
| DBT | [IHE RAD TF-2 Rev 23.0](https://www.ihe.net/uploadedFiles/Documents/Radiology/IHE_RAD_TF_Vol2.pdf) §4.16.4.2.2.1.3.9 | "The Image Display shall not skip slices during manual or automatic scrolling"; its note: "if the Image Display is unable to keep up …, then the display will show all slices rather than scrolling faster". A note: "a maximum scrolling rate of at least 25 frames per second for an entire 5 MP display is desirable" |
| DBT, mammography | [ACR–AAPM–SIIM practice parameter, image quality in mammography](https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=140) (2022, amended 2023) | §V.C.1: "It should not take more than 3 seconds to retrieve an image from online local storage and display it on a workstation" — the only latency number found. §V.B: DBT displays "should incorporate technology to compensate for image blur during scrolling via optimized frame rates", no number |
| mammography | same, §V.B; IHE RAD TF-2 §4.16.4.2.2.1.1 | displays show "a set of current and prior 4-view mammograms (left and right CC and MLO views) simultaneously"; hanging protocols "tailored to user preferences". No view order is prescribed by either |
| US, XA cine | [DICOM PS3.3 §C.7.6.5](https://dicom.nema.org/medical/dicom/current/output/chtml/part03/sect_C.7.6.5.html); IHE RAD TF-2 §4.16.4.2.2.6.9 | Recommended Display Frame Rate (0008,2144) and Cine Rate (0018,0040) in frames/s, Frame Time (0018,1063) in ms; IHE: "The default shall be the frame rate specified in the DICOM attributes, if present", no timing requirement |
| echo | [ASE 2019 comprehensive TTE](https://www.asecho.org/wp-content/uploads/2019/01/2019_Comprehensive-TTE.pdf) §I.A.10 | "higher frame rates are desirable", no number |
| XA | Badawy et al., Cardiol Res Pract 2018, one centre ([full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC5925206)) | 15 fps cine as the baseline; "10 fps/low" recommended, which "did not impact on the diagnostic utility of the images" |

The [ACR–AAPM–SIIM technical standard for electronic practice](https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=136)
states no latency or frame rate: "retrievable in a time frame appropriate to the clinical needs" (§III.E.4). No
published figure was found for non-cardiac ultrasound cine rates, for CC- or MLO-first, or from RSNA or SIIM on
scroll latency. Two consequences for what is already written here: the 9 slices/s that
[`adr/stride-is-bandwidth-conservation.md`](adr/stride-is-bandwidth-conservation.md) works with is not a source's,
and a measured 25–30 fps is three times it; and IHE's DBT rule forbids the skipping that ADR chooses, during
scrolling.

**Candidate asking patterns.** Each with where it comes from, what it assumes, and the one lab measurement that
would decide it. A **scroll trace** below is a scripted sequence of on-screen frames, played into the viewer; none is
built.

1. **Outward from the frame on screen**, alternating below and above, to the whole series. *From* Cornerstone3D
   `stackPrefetch`. *Assumes* the next frame is as likely below as above, and memory holds the series. *Decides:* the
   share of frames shown exact when the trace reaches them, against today's index-order fill, on a drilling trace
   (a sawtooth over a third of the stack) at 25 slices/s, on the five-link total-time links (queue row TOTAL).
2. **Direction-aware run-ahead**: two either side after a jump, then the frames ahead growing with each single step,
   to a cap. *From* Cornerstone3D `stackContextPrefetch`, OHIF's default. *Assumes* scrolling is runs of single steps
   and a jump means a fresh look. *Decides:* the same share on the same trace against pattern 1; it wins only where
   the link cannot fill the series before the reader turns.
3. **Coverage first**: ends and middle, then bisection or every k-th frame. *From* Weasis's series order and
   Cornerstone3D's interleaved volume load. *Assumes* the first move is a jump to anywhere, and a frame near the target
   helps until the target lands. *Decides:* the time until every frame is within k of one delivered, against the
   index-order fill, with the fill's total time beside it — the asked-first measurement paid two round trips
   ([`av1/README.md`](av1/README.md) §The order frames are asked in).
4. **Velocity-aware look-ahead**: frames ahead spaced by scroll speed. *From* no viewer surveyed; the stride ADR.
   *Assumes* the reader may scroll faster than the link delivers, and that skipping is allowed — IHE's DBT rule above
   says it is not. *Decides:* frames/s delivered exact against the trace's 25 slices/s on each link; if every link
   that matters keeps up, the pattern is not needed.
5. **Cine look-ahead by frame rate**: play once the frames buffered cover the rest of the run at the clip's rate.
   *From* cine playback at the DICOM rate (IHE, Weasis, Cornerstone3D's 30 fps default and its wait-then-move-on).
   *Assumes* Cine Rate or Frame Time is present and the link's frame rate may be below it. *Decides:* frames/s
   delivered exact against Cine Rate on `us_liver` and `usb_cine` on the five links; where it is above, playing at the
   first frame does not stall.
6. **The series on screen first, then the next series**, and in a multi-view study the views of the first hanging
   before priors. *From* OHIF's study prefetcher (waits for the series on screen), Weasis's thumbnail priority, the
   ACR and IHE current-and-prior four-view hanging. *Assumes* the hanging is known when the session opens. *Decides:*
   time to the whole first hanging with current views asked before priors against one fill of both; for four views
   alone no order shortens it (the av1 measurement cited above).
7. **The frame on screen above everything, without stopping what is in flight.** *From* Cornerstone3D's request
   pool (interaction at −5, prefetch at 0, each class sent to its own cap). *Assumes* in-flight prefetch is cheap to
   finish. *Decides:* already written as the one-queue protocol, [`WIRE.md`](WIRE.md) §Proposed: one queue.

Mapped onto the wire in the next section.

### Asking for a stack: the patterns on our wire

*Theory, 2026-10-28: **nothing here is measured**; each row names the measurement that would decide it.* The target
client (the owner's, 2026-10-28): a **view worker** owns the frame store, the cache and the paint, knows the frame on
screen, and posts the downloader its **want** over a `MessagePort`; the downloader turns wants into FoD messages and
keeps its records, the attempts and the ack rule (§The downloader). Fixed by ADR and not reopened here: priority is
the client's ask order through a FIFO server ([`adr/reject-server-ordering.md`](adr/reject-server-ordering.md)), no
wire cancel ([`adr/reject-server-cancel.md`](adr/reject-server-cancel.md)), a shallow client window
([`adr/client-window-depth.md`](adr/client-window-depth.md)), stride as bandwidth conservation
([`adr/stride-is-bandwidth-conservation.md`](adr/stride-is-bandwidth-conservation.md)). Out of scope: previews, lossy
delivery, the encoding. The use cases U1–U5 and levers L1–L4 are WIRE.md's on branch
[`claude/design-p2-ask-during-fill`](https://github.com/dary-dc/wt-pacs/blob/claude/design-p2-ask-during-fill/docs/WIRE.md);
the three scroll policies, measured (SCROLLPOLICY), are §What a scroll ahead asks on branch
[`claude/scroll-policies`](https://github.com/dary-dc/wt-pacs/blob/claude/scroll-policies/docs/WIRE.md). *Draft n*
marks an idea from an earlier internal draft; none is adopted without its measurement.

**A want** is an ordered list of frames the view worker does not hold, as ascending runs and single frames; it
replaces the one before. Leaving out what is held (draft 8) means holdings never cross the port. **The wire today**
([`WIRE.md`](WIRE.md) §FoD messages): `request_frame`, served in ask order; `stream_frames {from?, to?}`, one
ascending run; `end_stream`. An ask ends a running fill and the downloader re-issues the rest (§The downloader). So
any order that is not ascending rides only as asks. Fill and on-demand are the two ends:

| pattern | the want | on the wire today | gap | where | deciding measurement |
| --- | --- | --- | --- | --- | --- |
| **fill**, one end | the whole series, one run | `stream_frames {}`; the downloader's `fill` is a set, issued as runs from its lowest index still wanted | none | — | built: the total-time links (queue row TOTAL) |
| **on-demand**, the other end | the frame on screen alone, replaced each step | one `request_frame` a step; the viewer's on-demand mode cancels one still pending (`end_stream`), and an ask already sent stays owed | none | — | built: SCROLLPOLICY's cursor arm |
| **1 outward**, alternating | c, c+1, c−1, c+2, c−2 … to the series | asks only: no run goes downward or alternates. The downloader sends every ask at once, so the order is fixed on the wire before the first move | G1 | client-only | the survey's (share shown exact on a sawtooth trace at 25 slices/s, against the index-order fill), after G1's |
| **2 run-ahead by direction**, with the reader model (drafts 1, 5, 7) | after a jump c ± 2, then the window around the new frame, not the path skipped; while stepping, frames ahead growing to a cap with a tail behind (≈ 70/30), sized from reader speed × frame bytes against the measured link; a small warm window after frame 0; a direction change replaces the want | ahead: `stream_frames {from: c+1, to: c+k}`; behind: asks; each ends the run before it | G1, G2, G3 | client-only | as 1, against 1, with draft 11's share painted before the reader leaves; draft 12's blind control on the split and the cap |
| **3 coverage first** | ends, middle, then bisection or every k-th, then the rest ascending | asks in that order, then a fill: carried today ([`av1/README.md`](av1/README.md) §The order frames are asked in) | G1, for the order to survive a move; G5, for coverage to show | client-only | the survey's (time until every frame is within k of one delivered) |
| **4 by scroll speed**: stride, settle, gap-fill (drafts 6, 9, 10) | frames ahead spaced by speed; after a dwell (≈ 200 ms) the frame first, then its neighbours; on deceleration the holes nearest the cursor first, the stride ADR's undesigned gap-fill | asks; a settled frame already sent cannot move up, only one not yet sent can | G1, G4 | client-only; IHE's no-skip rule for DBT is the owner's, not the wire's | the survey's (frames/s exact against 25 slices/s; if every link that matters keeps up, nothing to build); a fixed stride and dwell as the blind control |
| **5 cine by frame rate** | an ascending run from c, the wrap a second run to c − 1; play when what is held covers the rest at the clip's rate | `stream_frames {from: c}`, then `{to: c − 1}`: carried today | a play gate, held frames against the delivered rate | client-only | the survey's (frames/s exact against Cine Rate on `us_liver` and `usb_cine`) |
| **6 the series on screen first**, then the hanging | wants across series | one process serves one series: another series is another session, competing at the bottleneck (U5) | G6 | **wire** | what two sessions cost each other, then the survey's (the whole first hanging, current before priors, against one fill of both) |
| **7 the frame on screen above all**, in flight kept | that frame first in the want | an ask ends the running fill (L1); with no fill running, it waits behind what is in flight and at most the window's asks | G7, or none if the want rides as windowed asks (G1) | **wire** for G7; client-only for G1 | G1's decides whether G7 is needed; ASKSTREAM's design B against today if it is |

**A hybrid is a want between the ends**, chosen by modality, study size and link, none of it measured: cine (US, XA)
is 5; a stack the link fills before the reader's first pass is the fill with the frame on screen asked (today); a
larger stack or a slower link is 2 or 1 behind a window. Where the series' bytes ÷ the link's rate cross the reader's
pass is the boundary, and no reader's pass is measured here.

**G1, the ordered want behind a window (client-only).** The downloader takes `fill` as a set and `ask` as one index,
and since 2026-10-03 sends every ask at once (the client window removed, [`adr/client-window-depth.md`](adr/client-window-depth.md)).
A FIFO server serves an order sent whole as it was sent, and nothing takes it back. The downloader would keep the
want and send only `D_min` of it ahead, re-reading it at each new want: what is not yet sent reorders for nothing. Reader speed sets how far the want
reaches and its split (draft 5), never `D_min`, which stays the link's (that ADR's correction of 2026-08-26).
`D_min` saturated the link six of six on the native harness (that ADR, E1); in the browser it was never measured.
**The deciding measurement, and the cheapest here:** the same frames as `request_frame`s held at `D_min` against one
`stream_frames` run, last frame and bytes, on the five total-time links, interleaved — a lab page and no server change.
A tie means patterns 1–4 and 7 need nothing from the wire; a loss means ascending stretches go as runs, which an ask
ends (G7).

**G2, the want's generation (client-only, draft 1).** Draft 1 drops at once every want not yet sent. A want that
replaces the one before does that, and the port is ordered, so no counter is needed (the request's generation went
with `cancel`, §Messages). Its worth is G1's: with
every ask already sent there is nothing unsent to drop.

**G3, orphans (client-only, draft 3).** A frame on the wire when its want is replaced still arrives: the server
serves what it was asked. The downloader can drop it, decode it behind the want, or decode it and let the view
worker's cache keep it; today's records cannot tell it from a fill frame and nothing counts it. Behind a window an
orphan count per reversal is at most what is in flight plus `D_min` (D). Dropping is not free: SCROLLPOLICY's
re-aimed fill, which drops an earlier run's frames, sent 29–37 % more packets than every step on today's server,
consistent with that drop and not isolated.
**Decides:** wasted bytes and decodes per reversal on the sawtooth trace, decoded behind the want against dropped.

**G4, the decoders and the gesture (client-only, drafts 4, 10).** The wire may run ahead of the decoders (§The
downloader) and the reader pause is proposed, not built. Draft 4, no new ask while every decoder holds `perDecoder`,
is G1's window counted at the decoders instead of the link; the smaller bound holds. Today one wheel event is one
step and one step one ask (`client/viewer/viewer.js` `show`); draft 10 puts the gesture-to-index layer in the view
worker above the want, so touch rate is never ask rate. **Decides:** gesture to paint and compressed bytes queued,
the window at the link against the smaller of link and decoders, on a 4× CPU cell, where decode binds (§Under a
throttled CPU).

**G5, the screen before its frame lands (client-only, drafts 2, 9).** The viewer holds the last frame painted while
its status names the new index (read from `show`). The rule is to choose: hold the previous, blank, block the gesture,
or paint the held frame nearest the cursor (draft 2). The last shows another frame than the one named, the survey's
neighbour copy, out of scope unless the screen names the frame it shows: the owner's call. Gap-fill on deceleration
(draft 9) is pattern 4's want, not a paint rule. **Decides,** with draft 11's metrics: the share of visited frames
painted exact before the reader leaves them (not built: a trace's on-screen frames against each frame's paint stamp),
gesture to paint (SCROLLPOLICY's stale and rest, for a scripted cursor), and wasted prefetch bytes (counted nowhere).

**G6, several series in a session (wire).** U5: one process serves one series ([`glossary.md`](glossary.md)), so a
hanging's second series is a second session. Carrying it in one is an FoD field naming the series and a server that
serves more than one; two sessions need no wire change and compete at the bottleneck, which is not measured. That
cost decides first.

**G7, a fill that survives an ask (wire).** L1: today an ask ends the fill; one queue (#96, design B in the design
branch's WIRE.md) keeps it, and `request_frame` no longer ends a fill. ASKSTREAM read it ahead of design D on the ask
round-paired, the strict reading undecided; the owner's question 3 there is open. It is needed only where a want mixes runs and asks, which G1 decides. The
ordering ADR holds either way: the server still serves the client's order.

**Draft 12, the blind control, applies to every estimator above** — the window, the 70/30 split, the cap, the stride,
the dwell: a constant that matches the estimator ships, the rule [`adr/client-window-depth.md`](adr/client-window-depth.md)
§Which depth ships already fixes for depth.

## The decoders

* **One module per codec behind one interface.** `decoder.js` loads `htj2k.js` or `av1.js` by the
  series' codec and posts what its `decodeFrame` returns; the worker has no codec in it
  ([`decode/README.md`](decode/README.md) §The decoder worker's hand-off).
* **One decoder object per worker, reused** — safe because `lab/decode-bench/parity.mjs` is
  byte-identical on every fixture. A reused decoder hands back the *previous* frame's pixels when a
  parse fails, so `decodeFrame` refuses a frame whose output is shorter than its header declares
  ([`decode/README.md`](decode/README.md) §A frame that did not decode).
* **Pixels written once, into an `ArrayBuffer` the decoder transfers** to the consumer: one owner at a
  time, counted by the collector (*corrected 2026-12-03*: a `SharedArrayBuffer` until then;
  [`client/evidence/navigation-memory.md`](client/evidence/navigation-memory.md) §7). Nothing the product
  runs needs cross-origin isolation; the lab's `pixels: "shared"` does, and the `wait` clock that did was deleted
  2026-12-22 (last at `b1c7a996f`) ([`client/evidence/isolation-need.md`](client/evidence/isolation-need.md)).
* **Sign extension and the sample range in one pass**, or in the decoder's own pack where the build
  provides it ([`decode/README.md`](decode/README.md) §The range in the pack).
* `frame` goes to the consumer; `done` goes to the downloader, carrying the wire buffer back to the
  ring. The compressed bytes never reach the page.

**How many.** A start parameter, default **`min(3, hardwareConcurrency || 3)`** since 2026-10-03 (the
owner's ruling, on §Resources); before it, a flat 3. The other rule argued:
**Follow the queue** — start at one, add one while the decode queue stays non-empty across a dispatch,
retire one left idle — because at 20 Mbit a cine frame needs 0.34 of a desktop decoder and ~0.86 of a
phone's (arithmetic), so one decoder keeps up on every fixture; a pool that resizes must keep both
dispatch clauses (asks first, at most `perDecoder` a decoder) while it resizes. The
default is measured at two and four cores only. *Built since as a lab flag and measured
(*Follow the queue, measured*, below); the default is unchanged. Removed since (row 224, REJECTEDPATHS), not
adopted; it is at `ba408823`.*

**Follow the queue, measured** (queue row DECODEPACE, protocol L5 of the decode levers' protocol on
`claude/av1`). `followQueue` on the downloader, off by default: one decoder at the start, one more when frames
stay queued after a dispatch, up to `decoders`; a decoder that finishes with nothing queued leaves the pool
alive and is taken back before another is made. `downloader.test.mjs` held both clauses through the resizing; since
the flag's removal (row 224) its `startOnNeed` test did, and since `startOnNeed`'s (2026-12-25, the owner's yes) its decoder
pool test holds them on a fixed pool.
The total-time measurement's harness (queue row TOTAL), the delivered OpenJPH build in both arms, whole sound series — tomosynthesis 29 × 614×1359
and full-field 4 × 3328×4096 — on 20 and 50 Mbit and `lte-good`, 1× and 4×, headless Chromium 141 on 3 of 4
cores, 16 rounds with the arms Williams-ordered, 6 336/6 336 frames exact, 41 of 384 visits `VOID`. Each
cell's CPU busy time and voluntary context switches (wake-ups) are summed over the decoder worker threads
from `/proc`, the downloader's thread left out. Pace against today, paired by round, every round (`VOID`
included); median [range] (rounds ≤ ×1.01):

| series, link, throttle | today, every frame | × fill | × CPU busy | × wake-ups | decoders used today → pace |
| --- | ---: | ---: | ---: | ---: | --- |
| tomosynthesis 20M 1× | 6 046 ms | ×1.000 [0.985–1.001] (16/16) | ×0.903 | ×0.299 | 1 → 1 |
| tomosynthesis 20M 4× | 6 066 | ×1.000 [0.939–1.009] (16/16) | ×0.921 | ×0.374 | 1 → 1 |
| tomosynthesis 50M 1× | 2 570 | ×0.999 [0.960–1.004] (16/16) | ×0.967 | ×0.357 | 1 → 1 |
| tomosynthesis 50M 4× | 2 588 | ×1.000 [0.990–1.012] (15/16) | ×0.851 | ×0.369 | 2 → 1 |
| tomosynthesis LTE 1× | 4 964 | ×1.000 [0.988–1.010] (15/16) | ×0.966 | ×0.453 | 3 → 1 |
| tomosynthesis LTE 4× | 4 924 | ×1.002 [0.938–1.013] **(12/16)** | ×0.905 | ×0.445 | 3 → 1.5 |
| full-field 20M 1× | 8 055 | ×1.001 [0.999–1.004] (16/16) | ×0.932 | ×0.209 | 1 → 1 |
| full-field 20M 4× | 8 320 | ×0.999 [0.978–1.018] (15/16) | ×0.921 | ×0.210 | 1 → 1 |
| full-field 50M 1× | 3 424 | ×0.998 [0.978–1.007] (16/16) | ×0.976 | ×0.183 | 1 → 1 |
| full-field 50M 4× | 3 682 | ×1.001 [0.979–1.012] (15/16) | ×0.924 | ×0.240 | 1 → 1 |
| full-field LTE 1× | 6 240 | ×0.998 [0.983–1.002] (16/16) | ×0.964 | ×0.206 | 1 → 1 |
| full-field LTE 4× | 6 484 | ×0.999 [0.973–1.015] (13/16) | ×0.953 | ×0.225 | 1 → 1 |

The strict reading, both visits not `VOID` (n = 9–16), agrees: medians ×0.998–1.002, and the same tomosynthesis
cell under the bar, 8 of 11 (the full-field LTE 4× cell also 8 of 11). **The fill holds; the CPU and the
wake-ups fall; the container stage does not pass its rule**, which asks every cell ≤ ×1.01 in 8 rounds of 10:
tomosynthesis on LTE at 4× is 12 of 16. There, the last byte arrives at ×1.001, and in rounds 1–3 the pace arm's
last byte came 50–64 ms later on one decoder with nothing queued: the overshoot sits in the trace's delivery more
than in decode, but the rule counts the fill as measured.

What the numbers say about the mechanism: **today's pool already decodes on one decoder** in 9 of 12 cells — the
least-busy dispatch hands each frame arriving at the wire's pace to the first, idle, decoder — and the other two
are started and never used. What follow-the-queue saves is their start: −2 to −15 % of the decoders' CPU and
55–82 % of their wake-ups a fill. Busy-at-once falls only where today used more than one (50 Mbit 4× and LTE on
the tomosynthesis); the mean busy is the same work, 0.05–0.59 decoders. Energy is not measured: a container
has no battery, no core types and no frequency a page can see. The run:
[`lab/av1/delivery/total-time`](../lab/av1/delivery/total-time/README.md) §Row DECODEPACE.
A multithreaded decoder is a separate question ([`decode/README.md`](decode/README.md) §Threads).

### The seams, traced

*Queue row SEAM, 2026-10-07.*

A frame's path, `client/transport/ts` → `downloader.js` → `decoder.js` → `htj2k.js` or `av1.js` →
`consumer.js`, was read end to end for checks made twice, paths nothing reaches and codec decisions.
**Merged:** the Emscripten glue's loading, written out in `htj2k.js` and `av1-dav1d.js`, is
`wasm-glue.js`; the refusal of a unit that does not follow its predecessor, written out in both AV1
decoder modules, is `continues()` in `av1-payload.js`, each decoder keeping its own last unit. Not
fewer lines (+26, −16, the new module's header included); what is gained is one place for each. **No dead path was
found** — every branch is reached by a product option or a clause (the client state-machine review's sweep, queue row CLIENT). **The codec
is decided once:** `consumer.js` refuses an unknown one before a worker starts and `decoder.js`
routes on it; which AV1 decoder takes a payload is `av1.js`'s alone. **Kept, and why:**

* *The owed frames are held twice*, by the transport's fill (to name what a dead session owed) and by
  the downloader's records (which outlive the session). One owner means a transport API change —
  structural, not built.
* *`groupLength` rides the decoder's `init` beside `decoder`*, not inside it: four lab workers speak
  that message, and folding it would change their protocol for one line.
* *A truncated envelope (transport) and an undecodable frame (decoder)* are different failures, not
  one check twice.
* *Built and not adopted:* groups (`wholeGroups`, `orphaned`, `decoderFor`'s group rule, ~25 lines of
  `downloader.js`, each decoder's continuity) and
  `decode: false` (lab and tests). Each is reached by a clause; none costs a frame that does not use it. *Corrected
  2026-12-01:* the preview port (`onPreview`), `mixed` in `av1.js` and `openingAsk: false`, listed here until then,
  were removed (last at `014822c5e`; [`client/design.md`](client/design.md), *Settings removed 2026-12-01*);
  `recycleAtBytes` (WebKit's 16 MB stall) on 2026-12-25 (§Recycling before the stall).

*The fill's time is unchanged*: the HTJ2K frames through `client/downloader/` as it was before the
row (`downloader_variant.sh bbdf08b`, decoders included) against the tree, the client state-machine review's harness and cells,
10 rounds interleaved, 12 of 160 visits `VOID` dropped, n = 8–10: after / before **1.00** in all 8
cells (fluoroscopy at 50 Mbit and 1×, 1 723 [1 720–1 736] against 1 725 [1 719–1 729] ms), slower in
29 of 68 paired rounds, 3 360/3 360 frames exact. The AV1 continuity check was not timed: it is one
comparison a unit, moved, not added.

## The consumer

Frames that were asked for are taken at once, fill frames at background priority, so a paint never
waits behind a fill. The harness's consumer checks each frame against the fixture's `.sha256`.

**Where a frame goes** — the page out of the pixel path, the frame store in the view worker, a cache of coded bytes
in the downloader — is [`docs/client/design.md`](client/design.md)'s, built and the one view since 2026-12-02
(*corrected 2026-12-06*: it read "a variant, not the default"). The consumer runs in the view worker, given the
`port` the page linked to the downloader, and the page forwards its triggers to it.

`DownloaderClient.connect(url, certHash, { onFrame, onError, want, survival, … })` →
`requestFrame(index)`, `want(indices, decodeFirst)`, `stats()`, `telemetry()`, `close()`. A want replaces the one
before; what is owed stays owed, and nothing is cancelled. A refused **wanted** frame has no waiter, so it reaches
the consumer through `onError({ frameIndex, reason, lost })`; a refused *asked* frame rejects its own promise. The
consumer keeps no timer: the downloader settles every ask. A downloader whose script does not load (a 404, a policy
refusal, a syntax error) fires only its worker's `error`, which fails `connect` by name rather than leaving it waiting. `url` and `certHash` may be promises;
the opening want's first run rides the session URL (§The opening ask). The page forwards the triggers a
worker cannot see — `visibilitychange`, `pageshow`, `freeze`, `resume` — as one message.

### Closing a client

**`close()` ends every worker the client started.** The consumer terminates the downloader when it
answers `closed`, or after 1 s if it never does (a downloader wedged in a long task), and names any
ask still outstanding `closed by the consumer` at that point. The decoders are the downloader's
nested workers and end with it; **the downloader does not terminate them itself**. A `connect` that
fails ends its worker too.

Before, every closed client left its downloader running: **one renderer thread and 2.5 MB resident
per client** — 40 clients took the renderer from 10 to 50 threads and 106 to 206 MB, three rounds
identical ([`../lab/worker-leak/run.mjs`](https://github.com/dary-dc/wt-pacs/blob/e0dd6d4fbcba596f78ea97c604422b2615970308/lab/worker-leak/run.mjs), Chromium 141 headless); after,
10–12 threads and 118–123 MB. **Terminating the decoders from the downloader as well strands it**:
10–12 of 40 downloader workers stayed alive, script dead, thread and memory held — a race
`client/contract/drive_page.cjs` checks for by counting leftover workers after every page.

**The check still trips, rarely, with the decoders left alone** (2026-10-30, the gate's four browser rigs repeated in a
shared 4-core container): 1 of 15 runs left one downloader alive after its client closed, 3 of 15 with four busy loops
on the cores, always in `dispatch`, from a different clause each time it was traced; 1 of 20 loaded on a tree before
[`docs/client/evidence/spanning-small-gaps-in-the-misses.md`](client/evidence/spanning-small-gaps-in-the-misses.md) §Experiment 1's `span`. The first traced clause alone: 0 of 100 loaded. Not fixed:
[`docs/client/evidence/spanning-small-gaps-in-the-misses.md`](client/evidence/spanning-small-gaps-in-the-misses.md) §Experiment 1: independent review.

## Capabilities

Every row passed on the downloader before the harness's path was removed (2026-10-03); its column is the record. **contract** is
`client/contract/run.ts` (bundled to `run.mjs`), every clause against every transport; **dispatch** is `run_browser.sh dispatch`,
the downloader against a stalling fake decoder so contention is forced; both are in `scripts/gate.sh`.

| capability | the harness's path | the downloader |
| --- | --- | --- |
| connect, single ask, fill; shared and per-frame stream modes | contract `workerSafe`, `cancellable`, `bothStreamModes`; server `stream_frames_range_arrives_whole_and_alone` (`a_batch_arrives_whole_and_in_ask_order` was removed with `request_frames`, `202644d`) | the same clauses plus `pushedFill`; `downloader.html` against the real server, byte-identical |
| a fill cancelled mid-way, the session still serving | `cancellable`; server `end_stream_stops_a_fill_on_the_wire` | `cancellable`; dispatch `lateFramesOfACancelledRequestAreDropped`, `aLateDoneDoesNotDropTheNewRequestsFrame`, `cancelCompletesAndUnblocksTheNextFill` |
| a closed session noticed at once, waiters failed; a live one's frame owed its full wait | `noticesClose` | the same — an in-flight ask is woken at once; an ask after the closure re-dials and is served |
| refusals delivered, none lost | `refusals.html` headless against a real server (`run_wire.sh`), both clients | a refused ask arrives with the server's reason; a refused fill through `onError` — dispatch `aRefusedFillReachesTheConsumer` |
| worker-safe clocks; transferable results | `workerSafe`, `transferable`; `client/scripts/check_worker_safe.sh` | the same: stamps across two worker boundaries non-zero and ordered, a delivered buffer movable. **Move-not-copy across the boundary is not page-observable** — a dropped transfer list arrives as a clone that still detaches, found by a mutant that passed |
| an ask during a fill, served before the fill's queue | `ask-during-fill.html` against a real server: the ask is served, the fill ends — 28 of 120 arrive, then nothing | the same page: the ask is served and the fill completes without being asked again, no frame twice; dispatch `askBeatsQueuedFill`, `promoteBeatsQueuedFill`, `asksTheWireForAnOwedFrame`, `reissuesAfterAsk` |
| `stats`; one dial serves later asks; re-dial after closure | `reportsStats` (removed 2026-12-25 with `inFlight`), `oneDialServesLaterAsks`, `redialsAfterClosure` | the same; `stats` answered on the page |
| 8-bit multi-component, 16-bit unsigned, 16-bit signed | `parity.mjs`, signed against ground truth an independent decoder confirmed ([`decode/README.md`](decode/README.md) §Signed) | 8-bit 3-component byte-identical in `lab/harness/index.html`; the others rest on the package, which sign-extends itself. **Not yet run behind the downloader on a signed series** |
| every decoded frame byte-identical to `.sha256` | `parity.mjs`, `lab/decode-bench/` | `lab/harness/index.html`, mutation-checked both ways: one perturbed sample turns every line to `MISMATCH`, every fifth frame dropped reports 9/12 |
| TS, WASM and WebSocket transports behind the same downloader | every clause against every transport; the gate requires the WASM package | `lab/scripts/downloader_both_clients.sh`: single ask byte-exact on TS and WASM, fill a tie (120 / 125 ms); WebSocket and the race in §What was built |

Every clause was broken on purpose and seen to fail by name. A mutant that passes is a finding about
the rig before the test: one WASM mutant "passed" against a package whose `cargo build` had failed
behind a `tail`.

## Results

### The container campaign

The container campaign ([`../lab/downloader-cost/`](../lab/downloader-cost/README.md)). 4
cores, loopback, 87 real HTJ2K frames of 512×512×3 (~430 KB each). Three variants, one fresh session
each, order rotated every round, **8 rounds**, 120 runs, no errors: **H**, the harness path — the TS
session on the page, a waiter per frame; **Dw**, the downloader with decode off, the like-for-like
comparison; **Dd**, the downloader decoding with three decoders, the product path. Median
[min … max], and Dw's rounds better out of 8. Reported, not decided on.

**Settled, ranges that do not overlap**: over an 80-frame fill the page's main thread does **95 ms
[85 … 128] on H against 14 ms [11 … 18] on Dw**, 8/8, and the page's JS heap peaks at **59 MB [55 …
70] against 31 MB [27 … 33]**, 8/8. *Corrected in place:* this said the renderer collects 139 times on
H against 0 on Dw; 139 counted `V8.GC*` trace events, most of them phases — H makes **one**
collection per fill and Dw none (§Under a throttled CPU). **Ties**: the fill, **233 ms [203 … 255]
against 230 [193 … 278]**, 5/8; a cold ask, **4.98 ms against 5.87**, 2/8, ranges overlapping — the
hop costs one ask under a millisecond, below what this rig resolves.

**An ask during a fill** (frames 0–79, the ask for frame 86):

| | H | Dw | Dw better | Dd |
| --- | --- | --- | --- | --- |
| ask → delivered at 10 % (ms) | 40.6 [25.7 … 45.9] | 36.7 [28.7 … 45.0] | 4/8 | 77.5 [64.5 … 92.8] |
| ask → delivered at 50 % (ms) | 36.1 [32.6 … 40.3] | 40.1 [33.8 … 49.9] | 1/8 | 41.1 [32.6 … 78.8] |
| ask → delivered at 90 % (ms) | 36.2 [30.7 … 41.3] | **24.0 [22.8 … 27.8]** | **8/8** | 32.9 [29.9 … 38.2] |
| fill frames delivered, ask at 10 % / 50 % | **23 / 53** of 80 | 80 / 80 | | 80 / 80 |
| fill issue → last frame, ask at 10 % (ms) | 63 (dead) | 230 [200 … 241] | | 478 |

The ask waits behind the frames already in flight, some fifteen here. At 90 % Dw wins every round;
that H's ask competes with the fill's parsing on one thread is a mechanism offered, not established.
**What differs is the fill**: on H the server ends it and nothing re-issues it, so 23 or 53 frames
arrive and the page holds waiters that would sit out 15 s; on Dw the fill completes in a plain fill's
time. On Dd an ask at 10 % waits behind the two frames each decoder holds — the dispatch bound's price.
The decode variant alone: 80 frames in **472 ms [435 … 481]**, decode-bound on four cores and not
transferable; main thread 33 ms, page JS heap peak 1.7 MB (the pixels are `SharedArrayBuffer`s the
page never copies); a cold ask 39.6 ms, one decode.

**Per frame, counted from the code**: Dd posts 3 messages (compressed to a decoder, pixels to the page,
`done` back), crosses 2 threads (a move, then shared memory) and copies the bytes 3 times (out of the
stream chunk, into the WASM heap, out to the `SharedArrayBuffer`); Dw posts 1 and copies once; H posts
none but holds a promise and a 15 s timer per frame on the page. Loopback in a container throughout:
the window the ask waits behind is this host's, and a long fat link holds more of it.

**Re-run on `641df69`, H's last run before its removal** (2026-10-02, workstation, 8 cores, headless
Chrome 148, the same page and variants, 12 rounds, 180 runs, no errors). Median [min … max], and the rounds
in which Dw beat H:

| | H | Dw | Dw better | Dd |
| --- | --- | --- | --- | --- |
| fill: issue → last frame (ms) | 270 [234 … 291] | 249 [231 … 273] | 8/12 | 472 [424 … 550] |
| fill: page main thread (ms) | 122 [107 … 136] | **19 [17 … 22]** | 12/12 | 35 [33 … 45] |
| fill: page JS heap peak (MB) | 52.7 [46.6 … 57.8] | **30.4 [26.5 … 33.5]** | 12/12 | 1.7 |
| cold ask (ms) | 5.9 [5.2 … 6.4] | 6.5 [6.0 … 7.8] | 3/12 | 44.8 [38.8 … 66.1] |
| ask at 10 / 50 / 90 % (ms) | 47.1 / 40.2 / 33.9 | 49.2 / 37.5 / **25.3** | 5 / 6 / 11 of 12 | 100.1 / 80.4 / 30.7 |
| fill frames delivered, ask at 10 % / 50 % | **23 / 53** of 80 | 80 / 80 | 12/12 | 80 / 80 |

The verdict is the same as the container's. Main thread and heap are settled. The fill is a tie, with
ranges overlapping. A cold ask leans H by 0.6 ms, the hop, with ranges overlapping. The fill dies on H
once an ask lands.

**After the removal** (2026-10-03, the same box and server binary; `641df69` against the tip with the
harness's page path, the window and the batch API gone, interleaved by rotation, 12 rounds, 240 runs,
no errors): the downloader's path is unchanged, as it should be, since nothing removed was on it. Dw
fill 246 [225 … 276] ms before, 244 [223 … 285] after (6/12); cold ask 6.1 [5.3 … 6.8] against 5.9
[5.0 … 7.2] (9/12, ranges overlapping); main thread 18 against 18 ms; every fill 80/80; Dd the same
picture (fill 456 against 464 ms, ranges overlapping).

### Under a throttled CPU

The same 80-frame fill on H, Dw and Dd at 1×, 4× and 6× Chromium CPU throttle, variants and throttles
rotated inside each of 5 rounds ([`../lab/downloader-cost/throttle.mjs`](../lab/downloader-cost/throttle.mjs)),
collections and task time per thread from each fill's trace, allocations sampled on the page:

| variant | fill, 1× / 4× / 6× | page collections (pause) | worker threads' time | page allocation, KiB |
| --- | --: | --: | --: | --: |
| H | 279 / 478 / 692 ms | 1 (3.0 / 13.4 / 15.0 ms) | 0 | 812 / 474 / 465 |
| Dw | 273 / 283 / 300 | **0** | 37–41 ms | 192–224, `consumer.js` 42–53 |
| Dd | 674 / 759 / 762 | **0** | 2 006–2 286 | 265–288, `consumer.js` 50–58 |

* **No collection happens on the downloader's page, or in its workers, at any throttle.** `consumer.js`
  allocates ~0.4–0.5 KiB a frame for the message it receives and ~130 B for what it hands on — far
  below a young generation, so the seconds of collection once predicted for a phone do not occur.
* **The throttle slows the page's thread only** — Chromium refuses it on a worker target — so the
  downloader's fill stays flat while H's slows 279 → 692 ms. `lab/scripts/cpu_throttle.mjs` slows
  every thread ([`decode/README.md`](decode/README.md) §The decode tail on a slow CPU).
* *Corrected in place:* the decoded path's page cost was read as 0.28 / 2.5 / 3.7 ms a frame at 1× /
  4× / 6×. That counted the handler twice — its call sits inside the dispatch event — and included the
  lab page's own handler. The product's share is **0.15 / 0.84 / 1.15 ms (Dd), 0.07 / 0.22 / 0.32
  (Dw)**.

Three decoders keep three of four cores busy through the Dd fill: the host saturates there. The
throttle is Chromium's, not a phone; allocations are sampled at 8 KiB.

### The hand-off

**Nothing is changed: the cost was counted twice (above), and on a slow CPU coalescing has almost
nothing to batch.** At 4×, a frame's 0.84 ms is ~0.22 deserialising the message, ~0.10 `#deliver` and
~0.24 the dispatch around it — ~4 % of a 4×-throttled main thread at a frame every 20 ms. What costs is
the message, not what it carries: [`port.mjs`](../lab/downloader-cost/port.mjs) posts the decoder's
message from a worker at a fill's pace, 80 frames, 7 rounds, and neither dropping the
`SharedArrayBuffer` nor the stamps separates from the product message, while **two frames a message
does** (0.101 → 0.068 ms at 1×, 0.385 → 0.212 at 4×, 7/7 each; 0.401 → 0.351 at 6×, 4/7).

**Why coalescing is not built.** Slowed as a phone would be — every thread — frames from the *same*
decoder never share an animation frame at 4–6×, and frames from any decoder do 15–33 % of the time.
Each decoder posts to the page itself, so per-decoder batching batches nothing and holding k frames
delays each by k − 1 decodes (80–120 ms). Batching across decoders needs a point they all pass — a hop
through the downloader or a shared ring the page reads — a change to §The decoders' shape for about
10 ms of a fill's main thread, less on the target link. Open for the owner (§Open).

### Resources

What the product path holds and burns, and whether the decoder count should follow the cores.
[`../lab/scripts/proc_sampler.mjs`](../lab/scripts/proc_sampler.mjs) reads each process's PSS and each
thread's on-CPU time every 100 ms; [`resources.mjs`](../lab/downloader-cost/resources.mjs) runs the
Dd fill and a cold ask with 1, 2 and 3 decoders, the browser pinned to 2 or 4 cores, at 1× and 4×
(every thread slowed) — a fresh browser a visit, everything rotated, 7 rounds, 252 visits. Medians:

| fill | cores | time, decoders 1 / 2 / 3 | page main thread | renderer PSS | JS heaps, all workers |
| --- | --: | --: | --: | --: | --: |
| 1× | 2 | 1 598 / **1 027** / 1 067 ms | 38 / 35 / 48 ms | 220 / 224 / 228 MB | 53 / 105 / 156 MB |
| 1× | 4 | 1 508 / 899 / **723** | 31 / 38 / 33 | 219 / 225 / 229 | 53 / 105 / 156 |
| 4× | 2 | 7 021 / **4 999** / 5 329 | 198 / 337 / 271 | 216 / 221 / 228 | 53 / 105 / 156 |
| 4× | 4 | 6 624 / 3 642 / **2 616** | 58 / 62 / 118 | 218 / 223 / 224 | 53 / 105 / 156 |

A second decoder shortens the fill in 7 of 7 rounds everywhere, a third in 7 of 7 on four cores and in
2 and 1 of 7 on two; no decoder count moves a cold ask (53–65 ms at 1×).

* **A decoder costs one thread and ~51 MB of JavaScript heap, but only ~4–5 MB resident**: the package
  reserves a 50 MB heap floor a 512² frame barely touches. Which one a phone kills a tab by is not
  measured. The GPU process (~35 MB), the browser (~99 MB) and the workers' total CPU (~1.5–1.9 s a
  fill) do not follow the decoder count.
* **The count should be `min(3, hardwareConcurrency)`**, the default since 2026-10-03. On two cores the third decoder is no faster at
  1× and slower at 4× (1/7), and starves the page's main thread; on four, three win every round. "More
  decoders" is not a lever. A phone reports its little cores too, so the rule bites only on two-core
  devices; whether a phone's scheduler behaves like this emulation is for a device.
* **The heap floor is a link-time choice**: on the decoder built from source with a 4 MB floor the Dd
  variant holds **16.3 MB against 161.4**, fill and cold ask identical to the tenth, byte-identical on all
  six fixture sets. Whether that build ships is a supply question ([`decode/README.md`](decode/README.md)
  §A build of our own).

## What a thread hop costs

Priced before the shape was chosen (`git show 90a7f64:lab/thread-hops/README.md`: workers
standing in for decode and receive, no transport, no decoder; headless Chromium 141, 4 vCPU,
cross-origin isolated so `performance.now()` is 5 µs and a one-tick difference is quantisation).

* **Relaying through the download worker costs ~0.1–0.2 ms while it is quiet** against a direct port,
  flat in frame size; **under a busy download worker it becomes unbounded** — 0.15–36.6 ms at 512 KB
  with the worker 9–12 % busy and the host at 70 % (queueing, not saturation), while direct stays
  within 0.05–0.27 ms. That load is far above the product's; it is the one that shows the failure.
* **A copy costs far more than any hop**: at 8 MB a frame posted without its transfer list costs the
  page's main thread **1.34 s per 237-frame burst against 17 ms transferred**, ~80×, 5/5 rounds at
  every size from 512 KB. A `SharedArrayBuffer` tracks the transferred frame and edges it at 2–8 MB.
* **Pulling each frame adds a `postMessage` per frame to the main thread.**

Both variants were mutated and moved as they should: `shared` given a transfer list delivers nothing, and
`direct` routed through the download worker takes relay's numbers.

### The downloader variant during a fill, against direct

Does the downloader worker lengthen the per-frame interval during a fill, against a client on the
page feeding the same decoders? [`../lab/decode-tail/`](https://github.com/dary-dc/wt-pacs/blob/e0dd6d4fbcba596f78ea97c604422b2615970308/lab/decode-tail/run.mjs) `page.js`
is the product path, `direct.js` the same TS transport on the page feeding the same `decoder.js`
workers by the same rule, so the downloader worker is the only difference. Driverless Chromium,
loopback, the 87-frame colour and 16-bit sets, 7 rounds interleaved, medians:

| decoders | set | interval, downloader | interval, direct | direct finished sooner |
| --- | --- | ---: | ---: | --- |
| 1 | colour | 16.84 ms | 16.98 ms | 4/7 — a tie |
| 1 | 16-bit | 6.92 | **6.63** | 6/7 |
| 3 | colour | **5.55** | 6.26 | 2/7 |
| 3 | 16-bit | 2.95 | 2.92 | 2/7 — a tie |

**No: nothing on this path is worth removing.** With one decoder the
interval *is* the decode; with three the downloader is level or ahead — its loop hands a frame to a
decoder in **0.04 ms** where the page's main thread takes **1.04**, and the pixel port delivers in
0.17–0.36 ms either way. The one cost, **+0.29 ms a 16-bit frame at one decoder (6/7)**, sits inside
the decode stamp: contention on this four-core host, which the colour fill saturates.

## Paint

**Built** as the product's paint sink: [`../client/paint/`](../client/paint/README.md), the gl route below in a
worker. It takes the DICOM grayscale pipeline (rescale, VOI LUT function, MONOCHROME1) and fit, zoom, pan,
quarter turns and flips, and is proved at 1:1 against a CPU reference. The route was chosen on a number,
measured ([`../lab/paint-floor/`](../lab/paint-floor/README.md)). **2d**:
every sample through a lookup table into a new RGBA `ImageData` at source size, onto an
`OffscreenCanvas`, scaled, handed to the main thread as a bitmap. **gl**: the samples uploaded to an
integer texture, window and level as uniforms, one draw at display size. The downloader's pixels are a
`SharedArrayBuffer`, which can back `texImage2D` but never an `ImageData`, so the 2D route's copy is
structural.

Headless Chrome 148 on an integrated laptop GPU (`--use-angle=gl`; default headless is software, and a
run that does not print its renderer is not a GPU measurement). Three passes of twelve paints a route a
cell, interleaved and rotated. **The box saturates at one 60 Hz frame**; nothing is claimed for a faster
display. DPR 1, identity window, main-thread ms a paint:

| set | 2d | gl | 2d / gl | 2d allocates |
| --- | --- | --- | --- | --- |
| 512² signed 12-bit | **7.55** [1.8 … 13.5] | **0.34** [0.1 … 0.5] | 22× | 1 028 kB |
| 512² RGB 8-bit | **11.14** [2.2 … 31.0] | **0.43** [0.1 … 1.2] | 26× | 1 025 kB |
| 4096×3072 16-bit, shown at 768×576 | **105.36** [88.3 … 181.0] | **5.73** [5.0 … 18.9] | 18× | 48 MiB |

* **The floor for a 512² frame is a third of a millisecond, and the 2D route is 22–26× above it**; at
  12.58 Mpx it overruns by six frames. The gl route allocates nothing and lands inside one frame at
  every size. **Device pixel ratio moves neither route**: cost follows the source, not the display.
* **A new window costs the gl route under 0.1 ms at every size**; the 2D route remaps every sample.
  For a new frame the gl route's time is almost all the texture upload (5.70 of 5.74 ms at 12.58 Mpx):
  if it is ever too slow, the upload is the thing to attack.
* **Without a GPU the gl route frees the main thread and delivers later**: on SwiftShader at 512² it
  reaches the screen 2–3 vsyncs after the 2D route (24 paints a cell: a direction). A blocked GPU is a
  real device state.
* **The two routes are the same image**: integer windowing on both, bit-equal at 1:1 and every integer
  magnification (119.5 M samples); under minification they differ only on exact texel edges, where
  canvas 2D's own rule is not self-consistent. Six of seven mutations caught, the seventh equivalent.
  A differential check proves agreement, not correctness; `frames.py` anchors the samples to the
  generator's `.sha256`.

**Not answered**: neither route filters when it minifies — 96.5 % of a 12.58 Mpx frame is discarded at
768×576 either way, which a resolution rung answers
([`adr/resolution-fitting-for-large-frames.md`](adr/resolution-fitting-for-large-frames.md)); nothing
here is a viewer or the target — the shape transfers, not the milliseconds. On a 60 Hz display a change
to one ask moves the median only when it crosses a 16.7 ms line.

## The viewer

The product's page (queue row VIEWER), built on the downloader, the decoders, the frame check and the painter
together ([`../client/README.md`](../client/README.md) §The viewer). It opens with the first want as the opening
fill and paints each frame as it arrives. Frames stay in memory in the view worker, the one view since 2026-12-02
([`docs/client/evidence/frame-store-owner.md`](client/evidence/frame-store-owner.md) §3, *Built*), up to the 256 MiB
memory window (*corrected 2026-12-06*: it read "on the page by default", true until the page view's removal). Behind it, the downloader keeps each frame's coded bytes (since 2026-12-01, [`client/evidence/cache-plan.md`](client/evidence/cache-plan.md) §11).

**The page check holds it** on the three series the DICOM-to-bundle ingest (queue row 89, INGEST) made from the lab's sets, each as HTJ2K and as AV1:
`ct_nlst` (a windowed, signed CT, 76 frames), `us_liver` (an RGB cine, 70 frames, cine run) and `dbt12_ea1141`
(tomosynthesis, 29 frames). In both headless Chromium 141 (SwiftShader) and Firefox 157.0.1 (Xvfb, Mesa llvmpipe),
on every series in both codecs:

* every frame received and exact;
* the protocol after the fill passed;
* the first, middle and last frame's readback at zoom 1 equal to the CPU reference byte for byte;
* the HTJ2K and AV1 readbacks identical.

Chromium decoded AV1 through WebCodecs and Firefox through dav1d-WASM.

Five mutants each fail the check by name:

* a frame dropped in the consumer: the fill did not complete;
* a sample altered in the HTJ2K module: not every frame exact;
* WebCodecs taken away: "decoded by av1-dav1d, not av1-webcodecs";
* the AV1 modules preloaded on an HTJ2K page: AV1 code fetched;
* the paint placed one row low: worst |Δ| 220–242 against the reference.

**It adds nothing to the fill.** Measured on the CT series: the viewer against total-time's page (the same
downloader and decoders, no paint), both timed from navigation. The baseline is not `lab/harness/cell.html`: it
does not decode, so measured against it the viewer would be charged for decoding, not for itself. The
total-time measurement's five links (queue row 23, TOTAL) at 1× and 4×, behind the relay, 12 rounds interleaved,
headless Chromium 141 on 3 cores. All 36 480 delivered frames were exact and checked `true`.
177 of 480 visits were `VOID` and are dropped, leaving 1–12 pairs a cell: n ≥ 10 is met only on r50000.

* **The fill**, viewer ÷ page, paired by round: ×0.994–1.004 (medians) on the fixed links and LTE, in both codecs.
  wifi-home's own spread runs ×0.86–1.53, n = 2–7.
* **The first exact frame on screen**: +55–148 ms at 1× and +212–331 ms at 4× over the page's first arrival, at
  576–847 ms and 974–1 195 ms from navigation. That is the first paint on a software renderer, which the page
  without a viewer does not do. A GPU's is not measured.

[`../lab/av1/delivery/total-time/README.md`](../lab/av1/delivery/total-time/README.md) §Row VIEWER says how to run it.

## The session open

**A cold open is three round trips to first byte**: the QUIC handshake, the CONNECT, and the frame.
The ask costs nothing of its own — a client-initiated stream opens locally, so it rides out with the
stream. Measured natively through `lab/scripts/link_impair.py` at 40, 80 and 160 ms, the phase fitted
against the round trip so the relay's floor and the crypto fall into the intercept
([`rig-limits.md`](rig-limits.md) §3): before early SETTINGS, session ready **3.00** round trips (+13.7 ms)
and first byte **4.01** (+17.7 ms); with it, **2.10 and 3.14**. In a browser the dial was 3.0 round
trips and is 2.1–2.5 with early SETTINGS; everything a page spends before it is
[`../lab/page-open/README.md`](../lab/page-open/README.md). A prerendered page hides the page's half
of a cold open, not the dial: the session and the worker complete only at activation
([`rig-limits.md`](rig-limits.md) §8; Chromium only).

**Every page-open lever, in round trips**: slopes against the link's round trip, headless Chromium
through the relay. "po §" is a section of [`../lab/page-open/README.md`](../lab/page-open/README.md),
"§" one of this file.

| lever | round trips | state | where |
| --- | --- | --- | --- |
| `preload` the config, `modulepreload` the shell and client, `preload` the worker graph | −3.1 / −5.1 / −6.2 to the session (TypeScript / WASM / downloader) | in `lab/harness/cell.html` and the lab's `downloader.html`; not in `lab/harness/index.html` (TypeScript and WASM figures: the harness pages, removed 2026-10-03) | po §The cuts, one at a time |
| the server's SETTINGS at 0.5 RTT (early SETTINGS) | −1.0 off the dial, every cell | **on**, a build-time patch | §Early SETTINGS |
| a handshake probe in every space | −1 when the server's first flight is lost | **on**, a build-time patch | §The losing phase, removed |
| the opening ask in the session URL (the opening ask) | −1.06 to the first frame at 1×, −1.52 at 4× | **on** since 2026-10-02 | po §The push in a browser, at 4× |
| the transport URL in the page, no config fetch | a further −1.24 at 1×, −0.73 at 4× | opt-in | po §The dial before the config |
| the page carrying the worker graph and the consumer (`page`) | a further −1.02 to the session, −1.14 to the first frame, on HTTP/2 | opt-in; a bundle or a blob alone moves nothing on HTTP/2 | po §The worker graph's boot |
| HTTP/2 from the static host | the config's round trip: 2.15 → 0.9 cold | opt-in; the template serves HTTP/1.1 | po §The first frame on a real host |
| an HTTPS DNS record with `alpn=h3` | −1.06 to every milestone | needs an HTTP/3 static host | §What production adds |
| `dns-prefetch` naming the transport's origin and port | −1.0 off the dial, when the transport shares the page's host | **on** in the image, from `WT_URL` (2026-12-23) | §What production adds |
| an ECDSA certificate, not RSA-2048 | avoids +1 on every cold open and reconnect | deploy advice | §What production adds |
| gzip; the order the page's files leave in; the worker graph un-gated from the config | 0 | gzip **on** in the template; the others not built | po §Compression and cache headers, §The order the page's files leave in, §The first byte on a fill |

A head-script dial reaches the session ~2 round trips sooner still, but Chromium cannot hand a
`WebTransport` to a worker, so it is a ceiling, not a shape a page can ship (po §The dial before the
config). Which opt-in rows to take is an owner decision (§Open).

### What production adds

The counts above use this tree's dev dial: a self-signed 450 B leaf pinned by hash. **Before it has
validated the client's address a QUIC server may send three times what it received**; a quinn Initial
is 1 200 B, so the first flight is capped at **3 600 B** and the rest waits a round trip. Chains from a
throwaway CA, padded as a public CA issues them (`lab/scripts/cert_chain_cells.sh` runs it all), flights read by `lab/scripts/first_flight.py`, slopes
over 40 / 80 / 160 ms, five variants interleaved, n = 7 a delay:

| variant | server's first flight | first byte | session ready |
| --- | --- | --- | --- |
| dev dial | 1 338 B / 2 datagrams | 4.03 rt | 3.03 rt |
| ECDSA P-256 chain | 2 810 B / 4 | 4.04 rt — a tie | 3.05 rt |
| RSA-2048 chain | **3 600 B / 3, then 240 B a round trip later** | **5.05 rt**, 7/7 at every delay | **4.03 rt** |
| RSA-2048, compressed | 2 870 B / 4 | 4.08 rt | 3.07 rt |

**An RSA chain costs a round trip on every cold open and reconnect (+60–80 ms at the target's round
trip); an ECDSA chain costs nothing — issue the server an ECDSA certificate.** Certificate compression
(rustls's brotli and zlib, no code of ours) bought the round trip back, −32.3 % on the
Certificate message; Chrome 148 offers it over QUIC, brotli only. Five crates and +1.29 MiB on the
binary, for what ECDSA gets with none, and no gain measured on a real chain: the feature was removed
2026-12-25 at the owner's yes; the script's compressed arms run at `9c7399ff8`. **A leaf-only PEM** makes the
browser fetch the intermediate over AIA on every cold open until cached; `deploy/check_equivalence.sh`
warns on one ([`../deploy/README.md`](../deploy/README.md)). The fetch's cost is not measured.

**The static plane** (S40, 2026-09-26; [`../lab/page-open/README.md`](../lab/page-open/README.md)
§The static plane). Every host behind a stub resolver one round trip away, the downloader page cold,
n = 7 at 40 / 80 / 160 ms. **An HTTPS DNS record with `alpn=h3` makes the first visit HTTP/3 and takes
one round trip off every milestone** (config 6.03 → 5.00, first frame 17.39 → 16.33; the handshake
7/7 at every delay) — it needs a static host that speaks HTTP/3, which today's nginx 1.24 does not.
**The transport on the page's host at its own port pays a whole lookup after the config**, +1.00
round trip on the dial, 7/7 against an IP literal: Chromium's host cache is keyed by port, and a
dial asks for `_port._https.host`. *Corrected in place:* S40 as identified said a port is free and
only a second hostname pays; a second hostname costs the same as a port, a tie. **A `dns-prefetch`
hint naming the transport's origin, port included, removes that lookup** — the dial ties the IP
literal's, 7/7 against today's. The hint is in the image's page, rendered from `WT_URL` (2026-12-23); the record is
a static host and a DNS change. **Re-run on the release's nginx 1.29.8** (2026-12-23,
[`transport/evidence/first-visit-round-trips.md`](transport/evidence/first-visit-round-trips.md)): the record's round trip holds
to the page, and the config lands 0.95 round trips after today's, the page's later modules waiting behind the decoder's WASM; the transport on the
page's own name at UDP 443 takes a round trip off the dial, as the hint does.

### The opening ask

**The ask in the session URL**, `?ask=fill:0-486` (`?ask=frame:42` too, until 2026-12-22: `WIRE.md` §The opening ask). `SessionRequest::path()` is
readable before `accept()`, so the server opens the media stream behind its own accept while the client
is still opening its control stream; no crate patch. The control stream is unchanged and owns every
later ask; a session with no URL ask behaves as before. The URL is untrusted: the series resolves against
the configured root, and a malformed or out-of-range ask is ignored, the session going on as without it
(`WIRE.md` §The opening ask). **Corrected 2026-10-03:** this line said a bad ask is refused with
`FrameError`. Until that date only an inverted fill (`fill:7-3`) was, once the control stream opened; an
out-of-range one was ignored, and a fill with a non-numeric end (`fill:abc-xyz`, `fill:3-x`) was widened
to the whole series or to its end. All three are now ignored (`an_opening_ask_is_taken_only_whole_and_in_range`).
A refusal in such a session, for a later ask, waits for the control stream: the prototype had none to
refuse on and dropped it (`an_opening_ask_is_served_behind_the_accept`).

**Worth −1.13 round trips to the first frame of a fill in a browser** — 13.44 against 14.57, seven
rounds a variant at 40, 80 and 160 ms, interleaved, against a ±0.2 spread on milestones it does not touch:
41 ms at 40, 178 at 160. Re-run 2026-10-02 (PUSH), 14 rounds Williams-ordered: −1.06 at 1×, **−1.52 at
4×**, and −1.9 / −1.8 with the URL inlined ([`../lab/page-open/README.md`](../lab/page-open/README.md) §The push in a browser, at 4×). **On by default** since 2026-10-02 (a measured win with no cell against it):
the client always sends it (its `openingAsk: false` was removed 2026-12-01) and the server always reads it (*corrected
2026-12-25*: `--opening-ask false`, which turned it off and which nothing passed, was removed). A dial that carries a fill
arms the silence watch as it opens (fixed 2026-12-01: a re-dial carrying the remainder was never judged silent). The URL carries one contiguous run, and no
host but this box's relay has served it. Both clients carry it, the WASM one since row 265
(2026-10-16; until then its downloader adapter asked the opening fill on the control stream). Two clauses hold it (honoured and optional; a
malformed ask leaves the session serving). A re-dial puts the fill's remainder in the new URL too.

### Early SETTINGS

**The server's SETTINGS at 0.5 RTT.** Chromium holds its CONNECT until the server's SETTINGS arrive,
and `wtransport` 0.7.2 opened the server's control stream only after the handshake completed.
[`../patches/wtransport-0.7.2-settings-in-handshake.patch`](../patches/wtransport-0.7.2-settings-in-handshake.patch)
(30 lines in `endpoint.rs`; since 2026-10-14 also the control stream's header and SETTINGS in one write, so the
half-RTT flight is at most two datagrams: [`transport/transport-conclusions.md`](transport/transport-conclusions.md)
§3, *Firefox's 6 s stall*) takes the server's `Connecting` to 0.5-RTT with `into_0rtt` and starts the
driver on it once the ClientHello is whole — on both of the library's server entry points, `Endpoint::accept` and
`IncomingSessionFuture::with_quic_connecting` — so SETTINGS ride the handshake flight (RFC 9114
§6.2.1 allows it). It still waits for the handshake before reading the client's SETTINGS and CONNECT,
so a `SessionRequest` exists only after a completed handshake, and early data stays off. **On by default.** *Corrected in place:* this was first
said to halve the round trip and to need a fork; it removes the whole of it — Chrome sends its CONNECT
with its Finished once it holds the SETTINGS — and is carried as a build-time patch:
[`../scripts/patch_crate.sh`](../scripts/patch_crate.sh) applies it with `git apply` (exact context, every hunk
or none) to the checksum-verified crates.io tarball, behind a `[patch.crates-io]` shim in `patched/wtransport/`;
dropping it is deleting that line. Patches are applied with `git apply` rather than GNU `patch`: git is already a
prerequisite, so `patch` is not one. The one exception is the lab's libaom SVC encoder build
(`lab/av1/delivery/scalable/encoder/build.sh`). `settings_ride_the_handshake_flight` and
`settings_ride_the_handshake_flight_from_a_quic_connecting` hold it, one test an entry point (mutants
caught: the driver started after the handshake fails both; the patch before 2026-09-28 fails the
second). *Corrected in place:* until then the patch covered only `Endpoint::accept`; a server that
accepts its own QUIC connections and hands each to `with_quic_connecting` still sent SETTINGS a round
trip late — measured on the workstation, on a server built that way, 5.19 → 4.19 round trips to a
session, 7/7 at 40 and 80 ms (not re-measured here; this server uses `Endpoint::accept`).

**Worth one round trip off the dial**, in a browser ([`../lab/page-open/run.mjs`](../lab/page-open/run.mjs)
with `SERVERS=`, both builds behind their own relays, interleaved, 8 rounds at 0, 40 and 80 ms):

| variant | profile | dial, unpatched | dial, patched | rounds won at 40 / 80 ms |
| --- | --- | ---: | ---: | --- |
| ts | cold | 3.15 rt | **2.14 rt** | 8/8 · 8/8 |
| wasm | cold | 3.41 rt | **2.49 rt** | 8/8 · 8/8 |
| downloader | cold | 3.40 rt | **2.41 rt** | 8/8 · 8/8 |
| downloader | warm | 3.51 rt | **2.18 rt** | 8/8 · 8/8 |

At 0 ms the variants tie, as a round-trip lever must. Chrome's net log
([`../lab/scripts/netlog_dial.py`](../lab/scripts/netlog_dial.py), 18 of 18 sessions a variant at 80 ms)
shows the SETTINGS in the first flight and the CONNECT leaving before `HANDSHAKE_DONE`. From a TLS
page host the lever takes its round trip off the page's first frame in every cell
([`../lab/page-open/README.md`](../lab/page-open/README.md) §The first frame on a real host).

#### What early SETTINGS cost

**No bytes**: the SETTINGS take the padding of the server's 1 200 B Initial datagram, so the
amplification budget is untouched. *Corrected in place 2026-10-09:* since the driver waits for the whole ClientHello
(a ClientHello split across two datagrams otherwise never got SETTINGS: [`transport/transport-conclusions.md`](transport/transport-conclusions.md)
§3 *Firefox's dial on a slow link*), they ride the flight's second datagram, 217 → 245 B, sent with the first; Chromium's dial
ties (median 87.6 → 87.4 ms at 40 ms round trip, 20/20 each, alternated). **Under 1 % loss, no regression**: native session 2.04–2.13 round
trips against 3.07–3.14, 10/10; Chrome ready 169 against 251 ms, 34/40. **Under a blink** — a 150 ms
blackout at an offset into a cold dial at 80 ms ([`../lab/page-open/dial-blink.mjs`](../lab/page-open/dial-blink.mjs),
n = 5 an offset) — it wins by 80–340 ms everywhere but where the blink eats the server's first flight,
where it was **one round trip behind** (1 414 against 1 334 ms): the lost SETTINGS were recovered only
after the handshake. The native client has a second losing phase Chrome lacks — a blink over its
Finished and CONNECT, +220 ms, as RFC 9002 §6.2.1 predicts (not traced).

#### The losing phase, removed

Traced with `swallow`, which drops exactly the server's first flight
([`../lab/scripts/swallow_cells.sh`](../lab/scripts/swallow_cells.sh)): Chrome repeats its Initial from
+300 ms and quinn answers none; quinn's own probe fires at +1.001 s carrying **only the ServerHello**,
the Handshake flight follows a round trip later, and the SETTINGS are declared lost a round trip after
that. [`../patches/quinn-proto-0.11.19-probe-every-space.patch`](../patches/quinn-proto-0.11.19-probe-every-space.patch)
(8 lines): a server's handshake probe probes every space with data in flight, so the Handshake flight
rides it and a 1-RTT PING's ACK declares the SETTINGS lost a round trip sooner (RFC 9002 §6.2.4 bars
none of it). On by default. Session ready with the first flight swallowed, medians, seven rounds:

| client | round trip | unpatched | early SETTINGS | **early SETTINGS + this** |
| --- | --- | ---: | ---: | ---: |
| native | 80 ms | 1 328.5 | 1 411.7, 0/7 | **1 247.3**, 7/7 |
| Chrome | 80 ms | 1 332 | 1 414, 0/7 | **1 249**, 7/7 |

Clean dials tie with early SETTINGS alone, every other blink offset is within 2 ms, and at 1 % loss the worst
dial goes 1 416 → 1 250. `a_lost_first_flight_is_repeated_whole` holds it. *Corrected in place:* as
first written that test raced its client's own Initial repeat under load (1 run in 4); the client now
waits 3 s. **Untraced**: a client whose repeat reaches the server just before its probe may not get
the round trip back. Tried and not built: probing only the 1-RTT space (no more than early SETTINGS alone);
re-queueing the SETTINGS as data (the session stalled, cause not found). `--initial-rtt-ms 100` is a
larger, different lever here (−700 ms on every server), but not a default: its measurement's rule did not pass, so
quinn's 333 ms stays ([`transport/transport-conclusions.md`](transport/transport-conclusions.md) §3, *Measured:
IRTTMEASURE*; *corrected in place, row DOCSTRUE, 2026-10-14*: this line read as settled).

#### Other clients

Every other client this container could run ([`../lab/other-clients/`](../lab/other-clients/README.md)),
against both builds, at 40 ms, 5 rounds rotated. Session ready (quic-go: SETTINGS received) with the
lever against without: native 2.12 / 3.18 round trips, webtransport-go v0.9.0 2.17 / 3.21, aioquic
1.3.0 2.45 / 3.48, quic-go v0.53.0 1.13 / 2.20; h3 0.0.8 reaches only the handshake, 1.07 either way.
**Every client connects and takes the lever.** Through
[`../lab/scripts/half_rtt_deaf.py`](../lab/scripts/half_rtt_deaf.py), which makes any client one that
ignores 0.5-RTT data, it still works and **pays a round trip over no lever** (4.22–4.54 against
3.20–3.47; inferred, not traced); none of these clients does that on its own. Not the lever: the
server's HTTP/3 surface ends a non-CONNECT request with no response (`wtransport`'s behaviour), and
webtransport-go from v0.13.0 refuses the server for want of reset-stream-at. Upstream issue and pull
request are drafted, not posted ([`transport/upstream-wtransport-settings.md`](transport/upstream-wtransport-settings.md)).

### Hints in the session URL

Optional hints in the same URL — `&rtt=62&down=18000&cores=4&mem=4` — each one the server may
ignore. **Not built**; proposed only so the format has room. Nothing should be decided by them until
something measures whether they help, and WebKit declines both `navigator.connection` and
`navigator.deviceMemory` ([`CLIENTS.md`](CLIENTS.md) §On WebKit).

### The probe after the open

Chrome re-sends one small packet as a `PTO_RETRANSMISSION` shortly after a session opens: **spurious,
quinn's, one packet.** From Chrome's net log ([`../lab/scripts/netlog_pto.py`](../lab/scripts/netlog_pto.py)):
the ask goes in the packet after the control stream's header; the server's first data packet
acknowledges the header but not the ask, then fills its window, and the ACK of the ask waits a round
trip for the client's ACKs — ~163 ms at 80 ms, where Chrome's probe fires at ~146. quinn-proto 0.11.18
skips the whole Data space while the congestion window is full, an owed ACK with it, though RFC 9000
§13.2.1 wants it within `max_ack_delay` and an ACK-only packet is outside the window. Moving the
window proves it: at 80 ms **7 / 8** sessions with the default window, **0 / 8** with
`--initial-window-bytes 1000000`. It costs a 65-byte packet — no congestion reaction, no delay to the
first frame. Derived, not measured: an ask sent while a fill holds the window full can draw the same
probe. Fixed in quinn's own harness and drafted for upstream
([`transport/upstream-quinn-ack.md`](transport/upstream-quinn-ack.md)).

## Session survival

A session that dies is noticed by the downloader and resumed on the records it already keeps.
**Built in the lab's client** (`downloader.js`, and the page triggers in `consumer.js`); no wire
message, no server change. The screen-lock pair is not built.

### What this means for the stack choice

**QUIC connection migration is not available to a browser page.** A session is named by a connection
ID, not its 4-tuple, so migration was expected to carry a viewer across a Wi-Fi ↔ cellular handover —
one reason this transport was chosen. In Chromium's public source (`net/quic/` at `refs/heads/main`,
not pinned to a commit) `DedicatedWebTransportHttp3Client` observes no network change and creates its
socket once, never re-binding it; the migration code (`MigrateNetworkImmediately`,
`OnNetworkMadeDefault`, …) is in `QuicChromiumClientSession`, driven by `QuicSessionPool` over pooled
HTTP/3 sessions, which WebTransport is not. Absence of a code path, not a device result: **no phone has
been tried**, and WebKit's QUIC is not readable from source. *Added 2026-12-06* (
[`transport/evidence/connection-migration.md`](transport/evidence/connection-migration.md)): the text is now pinned at
`159.0.8154.59`, and the documents agree. Chrome's platform-status entry says WebTransport "does not use cookies, HTTP
authentication or socket pooling"; no Chromium, Mozilla or WebKit document says a WebTransport session migrates or does
not; the IETF draft (-17) and the W3C draft do not mention migration, and QUIC (RFC 9000 §9) allows it.

**The server half.** Per-core endpoints drop a rebound session in silence — **12 of 16 rebinds killed
it at four endpoints, 0 of 6 at one**, the `(W−1)/W` the hash predicts, with **no stateless reset**
reaching the client, which timed out at 30 001 ms. They are parked on a branch. This tree's single
endpoint migrates a port-only rebind: at 40 ms the session survived **16 of 16**, the next ask in 70 ms,
at 10 s and 30 s idle timeouts alike. Not modelled: a new IP address.

* **An application-layer reconnect is required whatever the server's shape**, and **it is a cold
  session**: Chrome offers no TLS ticket and pools nothing (§Resumption and 0-RTT), so §The session
  open's round trips are paid again on every handover.
* **The idle timeout is a detection bound, and the wrong instrument.** The effective one is the lower
  of the two ends ([`adr/transport-idle-sessions.md`](adr/transport-idle-sessions.md) §Picking the
  pair), so a 60 s server timeout leaves an idle session's detection at Chromium's 30 s. *Corrected in
  place:* this once said the 20 s / 60 s pair doubles a 30 s freeze; it cannot push detection past the
  client's bound. And **a fill does not freeze for 30 s**: with data owed Chromium ends the session in
  **6.55 s** (n = 7), `session closed: Connection lost.` The 30 s holds only for an idle session.

**What would change it**: migration symbols appearing in `dedicated_web_transport_http3_client.cc`
(re-read it before re-deciding), connection-ID steering on the server, a device reading.

### Detection by the bytes

**No byte for `stallMs` (3 s) since the oldest work still owed means the path is dead**, and each re-dial
that silence causes doubles the wait for the next until a session delivers a byte, when it is `stallMs` again.
*Corrected 2026-12-22:* the silence was counted from the last ask, so a reader asking every 250 ms held it off until
Chromium's own close at 6.4 s, and the doubled wait never came back
([`transport/evidence/stall-at-a-reading-pace.md`](transport/evidence/stall-at-a-reading-pace.md)). Both transports stamp `stats().lastByteAt` on every chunk
any stream delivers, so a frame slower than the wait is not a death while its bytes keep coming. Every
trigger — `online` / `offline` and `navigator.connection` `change` in the worker; `visibilitychange`,
`pageshow`, `freeze`, `resume` from the page — re-reads the silence and decides nothing else; on one
host the stall is the only one a path change raises.

*Retracted in place: the probe.* The first build answered a trigger with a probe ask for a frame
already delivered, with a deadline. **On a slow link it livelocks**: the stall fires between two slow
frames, the probe asks for a 428 KB frame that cannot arrive in time at 700 kbit and whose ask ends the
running fill, so the session is re-dialled and the fill re-issued, for ever.
[`../lab/session-survival/cells.sh`](../lab/session-survival/cells.sh) — headless Chromium, the
downloader against the real server through `link_impair.py`, 428 KB frames, both detections
interleaved on an idle box, 3–7 rounds a cell:

| cell | the link | probe (retracted) | bytes |
| --- | --- | --- | --- |
| cut | 20 Mbit, the path cut after 12 frames | noticed **5 006** ms [5 003–5 012] | noticed **3 016** ms [3 012–3 028] |
| radio | 80 ms, ordered ±10 ms jitter, Gilbert–Elliott loss | a false re-dial in 2 fills of 7, **1 never completed** in 600 s | a false re-dial in 3 of 7, all completed |
| blinks | 80 ms, a 1 s blackout every 5 s | none; 19.1 s a fill | none; 19.1 s a fill |
| slow | 700 kbit, 80 ms, 0.9 s queue | **0 of 7 completed** in 120 s | 7 of 7, **41.4 s**, no re-dial |
| deep | 700 kbit behind a 4.1 s standing queue | **0 of 7 completed** | 7 of 7, 52.9 s, one re-dial each |

**Two defects checked for.** *A replaced session left open*: not here — of 205 replaced sessions none
ended by idle timeout. *A frame's deadline counted from its ask*: **here, in three places** (both
transports' 15 s waiter, the consumer's timer) — six frames asked at once on the slow link failed 4 at
15.0 s while their bytes still arrived. Waiters now time from the **last byte**, the consumer keeps no
timer, and the burst delivers **6 of 6 in 31.2 s**; a server that accepts every dial and never sends
kept an ask waiting through doubling re-dials (*corrected 2026-12-26*: ~~now `tries` ends it~~; what is owed is now dialled for `redialMs` apart until it comes, §Re-dial and re-issue). Relay rates only — latency and completion, no
throughput; only the radio cell's re-dials are read, its fill time varying 20–54 s with the loss draw.

### Re-dial and re-issue

A dial that fails is tried again, the dials starting `redialMs` apart until a frame arrives, for as long as anything
is owed: nothing owed is failed by the re-dials (*changed 2026-12-26*: after `tries` dials every owed frame was failed,
which lost a fill at a Wi-Fi gone silent with mobile data up, [`client/evidence/a-frame-lost-in-an-outage.md`](client/evidence/a-frame-lost-in-an-outage.md)
§Owed past the re-dials). On the new session the downloader issues exactly what the records still owe —
the fill's remainder as a run, any outstanding ask again. Frames delivered, decoding or queued for a
decoder are untouched: **nothing that arrived is re-fetched or re-decoded**, which is why resumption
sits behind the records rather than behind a session-level retry. **A resume is the same request**: a session
**epoch** private to the worker fences the dead session's callbacks, and the page learns only when each
resume happened, as `telemetry()`'s `resumedAt`.

Deadlines `{ stallMs: 3000, redialMs: 1000, tries: 6, dialMs: 5000 }`; `survival: false` turns it off,
an object overrides them; nothing runs when nothing dies. **`tries` bounds an idle re-dial** (a network
change with nothing owed) **and a first dial whose series the server refused** (`session closed…`, [`WIRE.md`](WIRE.md) §Refusing a series);
a first dial the server did not answer, a full server's refusal included, is dialled `redialMs` apart until it opens, each
failure told to the page as `unopened` and shown on the status line (*changed 2026-12-27*: `tries` bounded every first dial, so
a reader turned away by a full server stopped after 7 dials with an uncaught page error and never got a picture once a place
freed, [`transport/evidence/admission.md`](transport/evidence/admission.md) §2026-12-27); a session that is accepted and then dies or stays silent before delivering is dialled again
`redialMs` after the last, as a refused dial is (*changed 2026-12-26*: `tries` bounded the re-dials since a frame
last arrived, across resumptions, and once they were spent what was owed was failed).
*Corrected 2026-10-03:* `tries` bounded the dials in one resumption only, so a server that accepted
every dial and never sent was re-dialled for ever at a doubling wait. Eight dispatch clauses hold it,
each mutated and seen to fail.
*Changed 2026-12-23:* the wait after a failed dial was a full `redialMs`, so a dial Chrome held to its own 4 s
handshake timeout across a short drop was followed a second late; the tries now start `redialMs` apart, and `tries` went
from 5 to 6 to cover as long a loss ([`transport/evidence/redial-after-a-drop.md`](transport/evidence/redial-after-a-drop.md) §4).

**`dialMs` doubles with each dial it ends, up to 120 s, and is 5 s again once a session opens.** Chromium
throttles WebTransport dials per page (frames and dedicated workers share one bucket, so the exact series'
failures delay the view's dials too): "Tracks a single \"bucket\" of pending handshakes. For frames and
dedicated workers there is one object per Page", and from a host's second failure on, each failed handshake
counts as pending for five minutes (`base::Minutes(5)`), each new dial waiting `10 * (1 << (pending - 1))` ms
times a random 0.5 to 1.5, at most 60 000 ms (`content/browser/webtransport/web_transport_throttle_context.cc`,
Chromium main, read 2026-12-04). A fixed 5 s deadline therefore closes every dial once about ten have failed,
before the browser lets it start, and a server back is not reached until the failures are five minutes old
(*corrected 2026-12-05*: this said never; a review measured the parent back 7 s after a 300 s outage and not
within 200 s after a 60 s one). *Measured* (headless Chromium 141, one
container, loopback, a closed port, dials 1 s apart; `claude/work-ledger:docs/queue/LOSSLESS-BACK/`): the
11th refused dial took 4.9 s; from the 12th each was still held at 5 s; with the server started on the port, 12
more dials at 5 s all timed out, while one with no deadline opened after 18.5 s. The bound sits above the
throttle's longest hold, 90 s. `aDialHeldBackPastItsDeadlineIsWaitedOut` holds it (three mutants caught), and
`onlyATimedOutDialLengthensTheNextUpToItsCap` that a refused dial leaves the deadline and that it stops at 120 s
(doubling on any error, a 40 ms and a 240 s cap caught).

### Recycling before the stall

WebKit bug 319818: QUIC flow control never refills, so a session stalls after 16 MB of `MAX_DATA` —
on every iPhone browser, by report. *Corrected 2026-12-25:* this said "not reproduced: no WebKit runs here"; Safari
on macOS 15 stalls after **7 frames** a session whatever their size, and on macOS 26 once in three after 23 MiB
([`transport/evidence/safari-session.md`](transport/evidence/safari-session.md), *measured* on two CI runners, loopback;
no iPhone). Today's client survives it as a death: `stallMs` of silence, a re-dial, the remainder re-issued.

**Retired 2026-12-25: the byte trigger.** `recycleAtBytes: N` dialled the next session past three quarters of N
delivered on one, closed the old one once the new was ready and issued the records' remainder on it, as a resume
does; the lab server's `--stall-after-bytes N` made the bug's shape (N media bytes a session, then nothing and no
FIN). No page set the trigger, and safari-session.md shows a byte budget would not have prevented the stall it saw
(a bound by frames). Both are gone, with their clauses and `recycle_cells.sh`; the swap itself, `recycle()`, stayed
for the lab's network-change arm `networkChange: "recycle"` until that arm went on 2026-12-26 and `recycle()` with it
([`redial-after-a-drop.md`](transport/evidence/redial-after-a-drop.md) §6; *corrected 2026-12-26*, was "stays"); its test `aRecycleAsksOnlyWhatIsOwed` (`downloader.test.mjs`)
holds the two claims the removed clause made (the owed ask re-asked on the new session; with no ask owed, the new session
asked for the remainder and nothing that arrived) (*corrected 2026-12-25*: its no-ask case added; before it, the test held
the asks' half alone, and `recycle()`'s own fill dropped passed the suite). The code as it was: `git show 851d5130c:client/transport/downloader.js`. The readings below stand as measured.

**What it cost** (`lab/session-survival/recycle_cells.sh` at `851d5130c`,
2026-10-02): headless Chromium, the downloader (`decode: false`) through the relay at 20 Mbit with a
200-packet queue, a 61 MB fill (87 frames of 701 KB), N = 16 MiB, 7 rounds Williams-ordered, each
run its own server and relay, `--self-timing` (two runs `VOID`, dropped), 609 of 609 frames
bit-exact in every variant. Fill time, median ms, and the lead over `none`; every variant's range is under
±40 ms, so each lead holds in every round:

| variant | 40 ms | 80 ms | 160 ms | gap at each swap (40 / 80 / 160) |
| --- | --- | --- | --- | --- |
| `none` — no stall, no recycle | 24 967 | 25 186 | 25 705 | — |
| `reactive` — the stall, today's client | **+22 500** | **+23 410** | **+25 440** | 3 stalls: 3.8, 6.8, 12.8 s at 40 |
| `proactive` — the stall, `recycleAtBytes` | **+2 120** | **+2 186** | **+4 830** | 814 / 827 / 1 492 ms, 4 a fill, no stall |
| `recycle` — no stall, `recycleAtBytes` | +2 116 | +2 192 | +4 830 | 813 / 833 / 1 491 ms |
| `late` — the stall, a mutant that closes, then dials | +1 326 | +2 527 | +5 212 | 616 / 915 / 1 585 ms |

* **Today, the stall nearly doubles a 61 MB fill** (+22.5 to +25.4 s on ~25 s): three stalls, each
  waiting out `stallMs`, and the wait doubles after each re-dial it caused (§Detection by the
  bytes), so the third costs 12.8 s. Since 2026-12-22 a session that delivered gives the wait back, so each
  stall here would wait 3 s (*theory*, not rerun).
* **Recycling takes that to +2.1 s at 40–80 ms and +4.8 s at 160** — four swaps, ~0.53 s each at
  40–80 and ~1.2 s at 160: the frame in progress thrown away, the old session's standing queue, an
  ask's round trip and a fresh slow start (the decomposition is arithmetic, not measured).
* **On a healthy session it costs the same** (`recycle` against `proactive`, −2 to +8 ms paired):
  8.5 % of the fill at 40–80 ms, 18.8 % at 160. Shipped everywhere it would charge every browser
  that does not stall; it belongs where the stall is, and **the detection rule is a device's**.
* **The pre-dial is worth less than the dial it hides.** The mutant pays the dial (~2 round trips)
  at each swap and expected to lose by that; it **wins at 40 ms by 792 ms a fill (6/6)** and loses
  by only 341 at 80 (6/6) and 381 at 160 (7/7) — 85–95 ms a swap, not 160–320. A swap on `ready`
  discards the frame in progress, so the link's time during the dial is spent on bytes thrown away;
  the late dial closes on a frame boundary and overlaps the old queue's drain with its handshake.
  *Not built:* the swap held to the next frame boundary after `ready`.
* **A rig trap this row found:** the relay forwarded every pair to the client it last heard from,
  so a replacement dialled while its predecessor still sent swapped packets with it — dials of
  0.16–2.1 s and a replacement condemned for silence. Fixed and read back
  ([`rig-limits.md`](rig-limits.md) §3); every number above is on the fixed relay.

Not measured: a real iPhone's stall, the 7 600-stream limit the bug also reports, and a link that
is not a flat 20 Mbit.

### The measurement this owes

**The cut** (`link_impair.py`'s `cut`) blackholes the client port the session is on for good and
rebinds its own upstream port: the old path gone, a new one working, **and nothing telling the
client**. A blackout is not this — the same path comes back and QUIC recovers by itself. Method:
[`../lab/session-survival/README.md`](../lab/session-survival/README.md). 428 KB frames at 20 Mbit, a
fill of 80 cut after 12, **7 rounds**, variants interleaved; `today` is `survival: false` plus a page that
re-asks for everything missing the instant the fill is reported gone — a generous baseline. Median
[min … max] ms from the cut:

| variant | noticed | first frame after the cut | fill completed | frames failed |
| --- | --- | --- | --- | --- |
| `today` | 6 552 [6 539 … 6 558] | 6 745 [6 740 … 6 758] | 7/7 | **476** (68 a round) |
| built, probe design | 5 010 [4 996 … 5 023] | 5 191 [5 172 … 5 216] | 7/7 | 0 |

*Superseded in place:* the built row is the retracted probe; by the bytes the cut is noticed at
**3 016 ms**. What stands: **the resume costs ~180 ms**, a dial and a frame; detection is the deadlines
and nothing else; today the fill **fails** with every owed frame named, built it **completes by
itself**. A shorter `stallMs` is not a default — it must outlast the longest legitimate gap between
frames (428 KB at 1 Mbit is 3.4 s); a wait derived from the fill's own pace is not built. The platform
triggers are covered by clauses, not by this campaign.

### A dial that never settles

WebKit bug 319879 (Safari 26 on macOS): the server answers the CONNECT with 200 and `ready` never
settles. **Not WebKit's alone**: `series-server --hold-sessions`, a lab flag, takes each CONNECT and never
answers, and a bare `new WebTransport`, the TS and WASM clients and the downloader all stayed pending
past 180 s in Chromium 141 ([`../lab/dial-deadline/`](https://github.com/dary-dc/wt-pacs/blob/e0dd6d4fbcba596f78ea97c604422b2615970308/lab/dial-deadline/README.md)) — neither
Chromium nor QUIC's idle timeout ends it. An overloaded server that stalls a CONNECT does the same.

**The deadline.** The TS and WebSocket clients take `dialMs`: a dial whose `ready` has not settled is
closed and rejected as a `DialTimeoutError`. The downloader passes 5 s — two lost handshake flights,
derived, not measured — and dials again, the first dial included (§Re-dial and re-issue). *Corrected 2026-12-22, in place:* this
said a dial refused outright is reported at once; Chromium fails a handshake that heard nothing for 4 s with the same
"Opening handshake failed." as a refusal, so a viewer opened under a 3.5 s blackout failed to start, 14 of 14; every
first dial that fails is now tried as a re-dial is, and starts, 7 of 7
([`transport/evidence/start-under-a-blackout.md`](transport/evidence/start-under-a-blackout.md)). **Chrome's `close()` on a connecting dial rejects `ready` at once**, so the deadline
must reject before it closes; the fake transport rejects the same way. Against the held server the
downloader failed at **29.1 s**, five dials 1 s apart, naming the deadline (*changed 2026-12-27*: a first dial unanswered is now dialled on, §Re-dial and re-issue; not rerun). Not built: `dialMs` in the
WASM client.

### Resumption and 0-RTT

**The server resumes already** — rustls's defaults, two TLS 1.3 tickets a handshake, no 0-RTT; the
native client was resumed 21 of 21 times (`git show 90a7f64:lab/scripts/client_hello.py`
decrypts each Initial) — **and resumption buys no round trip**: the flights are the same, only the
certificate drops (native, 7 rounds: 85.2 against 85.0 ms ready at 40 ms, 165.8 against 165.3 at 80).
**Chrome never offers a PSK on a WebTransport dial**: none of 216 dials in Chromium 141
(`git show 90a7f64:lab/session-resume/run.mjs`) — same page, new page, pinned hash or
CA-signed certificate, against a server accepting early data — carried `pre_shared_key` (inferred: no
session cache in its WebTransport client). **So nothing changes in the server.** 0-RTT would need the
server's early data, a `wtransport` that accepts a session before its handshake, and a browser that
sends it, for one round trip off a re-dial (derived). Every client message is a read, so it would be
safe until the URL carries a credential. Revisit when Chrome resumes WebTransport sessions.

**Careful Resume — a remembered congestion window for the reconnect — is not recommended.** It is
reachable (an `accept_with` in the settings-in-handshake patch, keyed on a server-issued token in the URL, not
on an address a carrier NAT shares), but **the push at open recovers the same slow start with no saved
state**: a first ask of 250 KB at 80 ms, 7 rounds, takes 461.6 ms fresh, 104.6 warmed, **130.1 with the
push**, 134.0 jumping to half the warmed window, 112.7 with both; behind a 10 Mbit, 20-packet queue the
push reaches the ceiling alone (313.7 against 302.8) and the jump is 38 % slower than it. "Jump"
approximates Careful Resume with no pacing, validation or retreat. What would reopen it: reconnects
with nothing to push, a bottleneck the push cannot fill in one burst on the target link, and a real
Careful Resume variant in that cell.

### A fill outlasts the screen lock

A 61 MB fill at 20 Mbit is 24 s; a phone locks well inside that, and a frozen page runs nothing. **Not
built, not measurable here**: a screen wake lock held only while a fill runs, and a deliberate close on
`freeze` with a re-dial on `resume` / `pageshow`, so the session dies on the client's terms with its
records intact — without the wake lock, which the platform may refuse. Chromium keeps no page with an
open WebTransport session in the back/forward cache (read, not measured).

## The TCP fallback

WebTransport needs UDP. Some networks impair it — Chrome's field data puts it near 5 % — and some
browsers have no WebTransport. **A WebSocket carrying the same envelopes takes over when WebTransport
cannot carry the page** (2026-12-22, the owner's choice): after a dial that never reached the server, remembered
for the host a day unless a WebTransport probe beside it reaches the server, and after a session proved silent with no network switch since it opened (a new connection type, `offline`, `online`, or the page back from away: where the browser names no network, the only signs, 2026-12-25), for the
rest of the page; a switch's silence re-dials WebTransport (2026-12-23,
[`client/evidence/release-on-an-android-emulator.md`](client/evidence/release-on-an-android-emulator.md) §Rerun)
([`transport/evidence/websocket-fallback.md`](transport/evidence/websocket-fallback.md) §Built).

**How fast a client knows** (`lab/scripts/udp_reject_time.mjs`, headless Chromium, 6 rounds
interleaved): a port answering ICMP unreachable rejects the dial in **2 ms**; a socket that swallows the
datagram in **4 004 ms**, Chromium's handshake timeout, not configurable from the page. A network that
impairs UDP drops rather than answers, so the realistic cost is **four seconds of blank viewer**.

**iOS.** WebKit bug 319818 (open): a WebTransport connection stalls after 16 MB because flow control
never refills, so a 61 MB fill would freeze **on every iPhone, on a good network** — read from the bug,
not reproduced. Recycling the session before 16 MB keeps QUIC there. *Corrected 2026-10-02 (the recycling
measurement, cloud queue row 105), was "nobody has measured what recycling costs":* with the stall emulated in the lab, today's client
takes a 61 MB fill from ~25 s to 47–51 s, and recycling to 27–31 s (§Recycling before the stall).

**What TCP gives up**: independent streams, so a slow frame blocks every frame behind it
([`adr/stream-shape.md`](adr/stream-shape.md)); loss recovery per stream; the idle behaviour measured
for QUIC; `stream_frames` as the same protocol. A degraded viewer beats none, but the contract
clauses about independent delivery are marked not applicable on it rather than green.

### Race it — removed 2026-12-22

*Corrected 2026-12-22, was "open both and use whichever is ready first":* the race was built (`race-session.ts`),
reached by no page, and removed for the fallback above, which pays the four seconds once a day a host where the
race paid a second handshake on every open and lost QUIC's streams on short links (the reasons:
[`transport/evidence/websocket-fallback.md`](transport/evidence/websocket-fallback.md) §D). Its last commit is `524e57ed0`.

### What was built

The frame path, the store and the planner are untouched; the wire mapping is [`WIRE.md`](WIRE.md).

* **Server** (`server/src/transport/websocket.rs`, `--websocket`): TCP on the QUIC port's number, the
  same certificate, `TCP_NODELAY`; `Link::WebSocket` beside `Link::Quic`, refusals through the same
  writer, which the session owns outright; one process serves both. Without the QUIC knobs, the `session path` line,
  or telemetry rows. The opening ask rides the upgrade's URL (WSA, below), with the same flag.
* **Client**: `client/transport/ts/frame-session.ts` is everything a session does whatever carries its
  bytes; `session.ts` and `ws-session.ts` are carriers over it, and the downloader takes either as
  `transport`, and the WebSocket's as `fallback` ([`CLIENTS.md`](CLIENTS.md) §The fallback).
* **Contract**: every clause runs against the WebSocket client, with the per-frame halves of two
  clauses and *a frame slow on its own stream holds no other* listed as not applicable (the race's five clauses
  went with it, 2026-12-22); `run_wire.sh` runs refusals and an
  ask during a fill over the WebSocket, raw and through the downloader.
* **The loopback smoke** ([`../lab/tcp-fallback/`](https://github.com/dary-dc/wt-pacs/blob/e0dd6d4fbcba596f78ea97c604422b2615970308/lab/tcp-fallback/README.md)): every frame
  bit-exact over WebTransport, WebSocket and the race, 3 rounds interleaved. No performance claim
  ([`rig-limits.md`](rig-limits.md) §3). **On loopback the WebSocket wins the race**, 57–58 of 60 dials
  (headless Chromium, debug and release server, 200 ms apart): with the round trip near zero the
  handshakes' work decides. On a link TCP + TLS + upgrade is three round trips against QUIC's 2.1, so
  QUIC should win by one — not measured.
* **WSA, the opening ask on the upgrade** (2026-10-02): the server reads `?ask=` from
  the upgrade's URL and serves it right behind the 101; `ws-session.ts` puts an opening fill there.
  **−1.03 to −1.09 round trips to the first frame**, every paired round: −43.6 ms at 40 (7/7), −83.8
  at 80 (10/10), −164.3 at 160 (7/7), the fill's end the same. The opening ask taken from the upgrade, for
  every WebSocket client. On by default, like the opening ask
  ([`../lab/tcp-fallback/`](https://github.com/dary-dc/wt-pacs/blob/e0dd6d4fbcba596f78ea97c604422b2615970308/lab/tcp-fallback/README.md) §The opening ask in the upgrade's URL).

**Before it is enabled anywhere**: a device check of the iOS stall and of recycling. **What the shaped
A/B on the workstation should measure**, variants interleaved: (1) a fill's wall time and per-frame
inter-arrival p99, WebTransport against WebSocket, at 40 and 80 ms, clean and at 1 % / 3 % loss — the
p99 is where head-of-line blocking shows; (2) an ask during a fill, which waits behind QUIC's send
window or TCP's socket buffer, not the same size; (3) each carrier's time to ready at each round trip — if TCP
wins short links, a head start for QUIC would; (4) on a network that drops UDP, the fallback's time to the first
picture against the four seconds.

## Open

Each item below is the owner's to decide, and is tracked here.

* **The decoder count**: `min(3, hardwareConcurrency)` is the default; a pool that follows the queue
  was built as two lab flags, off by default — `followQueue` (row 112; removed by row 224, at `ba408823`) and
  `startOnNeed` (row 142; removed 2026-12-25 at the owner's yes, unrun since), measured in
  [`decode/README.md`](decode/README.md) §Not yet tried (P-START), neither adopted (*corrected, queue row DOCFIX,
  2026-10-13*: this line said "not built"); a phone's scheduler (efficiency cores) and decode speed.
* **The reader pause** that bounds the compressed queue (§The downloader) — not built.
* **The server's module layout, R4** — `session/` beside `transport/`, with `SessionConfig`, `SessionPipeline` and
  `run_session`: written out, moves and renames only, not built and not approved
  (`git show ba408823:docs/server-design-proposal.md`, §R4).
* **Coalescing decoded frames across decoders** — a merge point for ~10 ms of a throttled fill's main
  thread: design it or drop it, the owner's call (§The hand-off).
* **An out-of-band cancel** that drops work already queued to a decoder — only if a phone shows a
  decode long against a switch.
* **One preallocated shared store per fill** in place of a `SharedArrayBuffer` per frame — estimated
  ~0.2–0.3 ms a frame, not run as such. A close relative was: P-COPY (row 134), each frame packed into a buffer in a
  shared decoder heap the page keeps — grey ×0.95–1.05, synthetic RGB ×0.866 at 4×, peak memory 5–25 MB lower, not
  adopted by a fixed bar ([`decode/README.md`](decode/README.md) §Not yet tried, P-COPY; *Net protocols*, COPYRGB).
* **The cache seam** (an interface, in-memory and OPFS behind it; whether it holds compressed or
  decoded frames is to be evaluated — and "all frames decoded" cannot mean all resident on a phone) and
  the paint sink — the sink is built (§Paint). *Superseded 2026-12-01*: the cache is the downloader's, coded bytes in
  OPFS ([`client/evidence/cache-plan.md`](client/evidence/cache-plan.md) §11); what follows is the decoded cache it
  replaced, removed then (in history at `claude/eval-release` `709c3096`). An OPFS cache must be evictable on WebKit ([`CLIENTS.md`](CLIENTS.md)
  §On WebKit). A design for both is proposed in [`docs/client/design.md`](client/design.md); the cache itself (window, layout,
  quotas, failure modes) in its §Proposed: the client cache in OPFS, **built 2026-10-27** behind the page
  (`client/view/store-worker.js` (removed 2026-12-01, last at `709c3096`)), and since 2026-10-30 behind the view worker's frame store alone (its §The core, assembled):
  decoded frames checked `true`, re-checked on read, no frame of a series on disk decoded again. Measured 2026-10-27
  on the page: a reopen beats a fetch and Chromium evicts by the rule; the memory window bounds nothing and Gecko evicts
  nothing. Fixed 2026-10-28: Gecko evicts by the rule; the window still bounds nothing, the decoder workers holding each frame. Its questions 2 and 6 stay open.
  *Where the page fails without it* (queue row 273, 2026-10-16): not on the dev host. Headless Chromium 141 and
  Firefox 157.0.1 each filled 8 GiB of decoded frames (1 024 × 2048², 16-bit, 3 of 3), ten times `dbts_b1`, the
  largest series [`FIXTURES.md`](FIXTURES.md) names (812.5 MiB decoded). So by the row's rule nothing is built.
  Past that the host ended the run, not the page: the run's memory cgroup allows 13 679 MiB, and 512 × 3328×4096
  (13 GiB) was stopped at 339–364 frames, about 9 GiB in. The page holds the decoded bytes and little else.
  Chromium's `measureUserAgentSpecificMemory` puts its window at the decoded size + 1 MiB and its workers at
  17–144 MiB. Firefox has no such API; its whole browser's PSS was 9.1 GiB at 8 GiB decoded. None of this says
  anything about a phone. Protocol and rows: [`merge-readiness.md`](merge-readiness.md) §273 VIEWERCEILING.
* **Survival on a device**: the Wi-Fi → cellular freeze and what the page sees; the triggers where a
  radio change and `freeze` are real; the screen-lock pair; whether 5 s suits a dial on a phone.
  Detection of a dead *idle* session with a server idle timeout below 30 s is not measured.
* **Which opt-in rows of §The session open to take** — the transport URL inlined, the page carrying the worker
  graph, HTTP/2 in nginx, the preloads on the downloader page: the owner's call.
* **An open page across a server restart** (row 271, built): §The downloader, *An open page follows a server
  restart*. Open beside it: a command after a closure dials once (`live`), so a step inside the restart window fails
  by name and the next step dials again; giving it `tries` is a separate change. A fill across a `compose restart` is
  not measured.
* **The opening ask beyond a contiguous first fill and this box's relay**, and **the TCP fallback** (the device
  check before enabling, the recycling cost, the shaped A/B).
* **Known defects** — each found by reading the code (2026-10-16 review), not reproduced as first written here. *Corrected
  2026-10-18:* one fixed, one shown not reachable:
  * *Fixed 2026-10-18.* `refill: "ask"` on the WASM client: the async `requestFrame` reached the wire after the
    sync `fillFrames`, so the server ended the fill it had just started and nothing re-asked the rest until the stall
    timer (`client/transport/downloader.js:235–236`). The WASM ask is now on the wire before `requestFrame`
    returns, as the TypeScript one is: `anAskIsOnTheWireBeforeItReturns` ([`CLIENTS.md`](CLIENTS.md) §The contract
    suite), which read `stream_frames,request_frame` on WASM before. Seen at the session, not through the downloader.
  * *Not reachable, 2026-10-18 (row 286).* A `set_nodelay` or keep-alive failure on one accepted socket counts as an
    accept failure and sleeps the loop 100 ms, so repeated connect-and-reset could hold the WebSocket to ~10 accepts/s
    (`server/src/transport/websocket.rs:123–124`). On Linux the options do not fail that way: 50 peers that reset with
    `SO_LINGER` 0 before `accept()` were each still accepted, and both options then succeeded. A fix that drops such a
    socket without the pause was built and passed its test (`7b3e9bdb`), but its only trigger was an injected failure,
    so it was not kept: a test hook in the accept loop for a case Linux does not produce. The real accept failure still
    paces: under `prlimit --nofile` 64 and 128, `EMFILE` held the loop at 10 failed accepts/s.

## Looked at and dropped

Read, not measured, unless it says so: a `SharedWorker` holding the session (no shared memory);
transferable streams (add a hop, chunks cross a port); posting one compiled module to the workers (the
engine already shares a compile per process); cheaper `postMessage` shapes and `scheduler.postTask`
for ingest (the crossing is not what binds, §Under a throttled CPU, and WebKit has no `postTask`);
`sendOrder`, `getStats`, `congestionControl` (absent in Chrome; *corrected 2026-12-23:* `getStats()` is present from
Chromium 160.0.8173.0, a pre-release build, [`decode/engines.md`](decode/engines.md) row 12); textures as the frame cache (0.34 ms a
paint for GPU memory lost on backgrounding); WebGPU for paint (nothing WebGL2 lacks here).
