# server

The WebTransport server: it reads a series bundle (`.sbnd`) once, or under `--root` each series a
session names while sessions read it, and serves each session the frames it asks for, as envelopes, over QUIC or over a WebSocket. This file is the map — how data moves and
which object does what. The bytes on the wire are [`docs/WIRE.md`](../docs/WIRE.md); every number
and every reason is in [`docs/adr/`](../docs/adr/README.md). Where this map and the code disagree,
the code is right and this file is corrected.

## Start-up

```
main.rs            flags: ServeConfig is flattened in, its flags and defaults declared on it
   │                                                           (TransportTuning is flattened into it)
run_server         load the TLS identity, print its SHA-256 for the client to pin
   │               bind QUIC: --bind's address, else dual-stack then IPv4 any, tried in order;
   │                 with --websocket, TCP on the same port
   │               --series: FrameStore::open — once per process: the bundle's index, the RWF_NOWAIT probe
   │               --root:   SeriesTree::new — nothing opened until a session names a series
   │               banner::print (wt_url=, cert_sha256=, frames= or root=, read_fast_path=, transport=, …);
   │                 wt_url and ws_url name --bind's address when it is a specific one, else 127.0.0.1
   │               Sessions::new { series, read_mode, mode, opening_ask, stall, cwnd_ahead },
   │                 warning for each lab lever that is on
   ├─▶ WebSocket accept loop (its own task)   one task per TCP connection
   └─▶ QUIC accept loop                       one task per session
```

## One session

Both transports end in the same place, `Sessions::serve`; they differ only in how a session opens
and in what `Link` writes to.

```
QUIC: handle_incoming                            WebSocket: websocket::session
   session request ── Origin admitted, else 403      TLS + upgrade (10 s deadline) ── Origin admitted, else 403
                   ── store_for(URL) before accept     ── the URL kept
   accept; a refusal closes with its code here      store_for(URL); a refusal is a Close with 4000 + its code
   ?ask= read against the store's frame count       ?ask= read the same; split the socket: sink → WsWriter
   Link::quic: one uni a frame, as each is sent,    Link::WebSocket(WsWriter)
     asks ranked above the fill
   control stream: accepted now, or — when an
     opening ask is being served first — later,
     handed to the Link through a oneshot
          │                                                │
          └──────────────────────┬─────────────────────────┘
                                 ▼
Sessions::serve(pipeline, opening ask, reader)
   ask reader task:  control stream ─ read_fod_msg ─ forward ─▶ Command ─▶ mpsc channel (ASKS_AHEAD)
                     RequestFrame → Frame · StreamFrames → Fill · EndStream · EndSession
                     a clean end of the stream stops the reader; a bad message becomes Command::Failed
   session task:     drive → steps, the loop below; then finish; then the reader is stopped
```

## The loop: one step at a time

```
steps:  Planner::next(poll the channel) ─▶ Step
          Serve { frame, next } ─▶ pipeline.serve(frame, next) = read, then write
          Refuse { frame, reason } ─▶ pipeline.refuse ─▶ Link::refuse (FrameError to the client)
          Wait ─▶ await the next ask (none left: the session ends)
          End  ─▶ the session ends
```

The `Planner` does no I/O, so its tests are plain `Vec`s. It holds up to `ASKS_AHEAD` asks beyond the
frame being served, refuses anything out of range (the only source of refusal text), and decides what
follows the served frame: `Next::Fill { after, first }` while a fill runs, `Next::Tiles(names)` otherwise. An
ask that arrives during a fill ends it and is served next ([`docs/WIRE.md`](../docs/WIRE.md) §An ask
during a fill).

## One frame: read, then write

```
read   Next::Fill  ─▶ FillReader  (built on the session's first fill frame)
                        the frame read earlier is already in hand, or read now;
                        the next frame's read is started; the kernel is asked to prefetch ahead
       Next::Tiles ─▶ TileReader  (built on the session's first tile frame)
                        the frame and the names behind it that fit get a slot each;
                        each slot: probe the page cache without waiting (RWF_NOWAIT)
                          whole frame cached ─▶ done, on this thread
                          short ─▶ the rest from the io_uring ring (built on the first miss)
                                   or, where there is no ring, from tokio's blocking pool
       both ─▶ the frame's buffer leaves as Bytes; frame_pool takes it back once it is sent
                                 │
write  Link::send_frame(frame, body) ─▶ 8-byte head + the codestream, uncopied
         Quic + shared      the session's one uni stream, frames in ask order
         Quic + per-frame   a new uni per frame, earlier asks at higher priority
         WebSocket          the head, then the body in 64 KiB binary messages
```

A failed read or write ends the session. A reader keeps the store it was built with: its ring
registered that store's file and its slots key on that store's offsets.

## How a session ends

* The client sends `EndSession`, or closes the control stream: the loop ends when it next waits.
* A write fails because the client went — it closed the session or stopped the stream: logged at
  info, `session closed by peer`. Any other failure: a WARN, `session ended`. Both print the whole
  error chain; what counts as the client going is [`docs/WIRE.md`](../docs/WIRE.md) §FoD messages.
* However it ended, `finish` runs: per-frame streams get two seconds to be acknowledged, a WebSocket
  gets its close frame. Then two log lines: `session path` (MTU, RTT, loss — QUIC only) and
  `session reads` (hits, misses, which reader, whether the ring was built), the latter when
  `ProductPipeline` is dropped, so every ending reports it.

## What runs where

| | |
| - | - |
| tokio workers | the accept loops, one task per session, one ask-reader task per session; every cached read |
| tokio's blocking pool | a fill's miss; a tile miss where there is no ring |
| the kernel's io_uring | a tile miss; its completion wakes the session task, parked on the ring's own fd |
| telemetry builds only | a drain thread writing rows; a path sampler task per QUIC session |

A read that is not already cached leaves the worker thread. Two disk waits stay on it, neither timed: a session
that ends with ring reads in flight drains them there (`TileReader::drop`, which must, so the kernel never writes
into a freed buffer), and a fill's `WILLNEED` advice is issued there. *Corrected 2026-10-16 (row 266):* this said no
task ever waits on the disk; queue row 258 (EXECGAP) is drafted to time both.

## The objects

| object | file | owns | what it is for |
| - | - | - | - |
| `ServeConfig` | `server/src/transport/server.rs` | the settings | everything `run_server` needs, and the command line: each field is its flag |
| `Sessions` | `server/src/transport/server.rs` | `Series`, modes | what every session is served with; `store_for` finds its store, `serve` runs one |
| `SeriesTree` | `server/src/media/series_tree.rs` | `--root`, a `Weak<FrameStore>` per open series | the store a session's URL names, opened on a miss on the blocking pool, closed by the last session out ([`adr/serving-by-uid.md`](../docs/adr/serving-by-uid.md)) |
| `Command`, `Step`, `Next` | `server/src/transport/planner.rs` | — | an ask in, a decision out, the reader it picks |
| `Planner` | `server/src/transport/planner.rs` | asks in hand, the fill | the next step, decided without I/O |
| `FramePipeline` | `server/src/transport/pipeline.rs` | — | the per-frame steps: `read`, `write`, `refuse`, `finish` |
| `ProductPipeline` | `server/src/transport/pipeline.rs` | the store, the `Link`, both readers | the steps as shipped |
| `RecordedPipeline` | `server/src/transport/pipeline.rs` | an inner pipeline, a `Tap` | telemetry builds: stamps each step, then delegates |
| `FillReader` | `server/src/media/read_path.rs` | the store, two buffers | reads a fill |
| `TileReader` | `server/src/media/read_path.rs` | the store, the ring, the slots | reads tile asks |
| `UringReader` | `server/src/media/uring_reader.rs` | the ring | io_uring for misses only |
| `FrameStore` | `server/src/media/frame_store.rs` | the bundle's file and index | where a frame is; reads that never wait, and reads that may |
| frame pool | `server/src/media/frame_pool.rs` | spare buffers | a frame handed to quinn whole, its buffer reused |
| `Link`, `Media`, `ControlStream` | `server/src/transport/link.rs` | the session's streams | the one writer of frames and refusals |
| `WsWriter` | `server/src/transport/websocket.rs` | the socket's sink | the same, over TCP |
| `SlowStartRestart` | `server/src/transport/restart.rs` | a Cubic controller | after a silence, slow start again instead of halving |
| `LossBound` | `server/src/transport/loss_bound.rs` | a BBR controller | `--congestion bbr-bound`: BBR under BBRv3's loss bound, opt-in |
| `Traced` | `server/telemetry/src/cc_trace.rs` | any controller | the `telemetry` feature only: its metrics and congestion events to `$WTPACS_CC_TRACE` and `$WTPACS_LOSS_TRACE` |
| `TransportTuning` | `server/src/transport/tuning.rs` | QUIC knobs | flags → quinn's transport config |

`server/src/transport/wire.rs` reads and writes the length-prefixed FoD messages on QUIC streams, and
`server/src/transport/link.rs` puts each frame on a stream of its own, asks ranked above the fill.

## Lab only

Off in a deployment, and documented where they are measured: the `lab-frame-cache` feature
(`LAB_FRAME_CACHE_BYTES`). Eight flags exist only in a build with the `lab-levers` feature
(`cargo build -p series-server --features lab-levers`, as every rig that passes one does), and a default build
refuses them: `--force-pool-reads` (every read a miss), `--hold-sessions` (a dial that never settles),
`--stall-after-bytes` (a session that stops sending), `--segmentation-offload false` (netem drops datagrams,
not GSO batches), `--send-window-follows-cwnd`, `--reply-repeated-initial`,
`--advise-tile-names` (row 259's arm T1, not adopted) and `--fill-resumes-after-asks` (an
ask during a fill, [`docs/client/evidence/ask-during-a-fill.md`](../docs/client/evidence/ask-during-a-fill.md)). Their wiring is `transport/lab_levers.rs`. `--congestion cubic-classify` is not in a default build at all:
its controller is the lab's crate [`lab/cc-classify`](../lab/cc-classify/README.md), which the `lab-classify` feature
compiles in, and the server holds only the flag's wiring. The `telemetry` feature, off by default, compiles in the crate [`telemetry/`](telemetry/) (the Tap and its report, path sampling,
the controller traces `WTPACS_CC_TRACE` and `WTPACS_LOSS_TRACE`), and the server holds `RecordedPipeline` and the tap's call sites;
the default build carries none of it, and `scripts/gate.sh` checks that by symbol and literal. The `lab-get` feature
adds `--lab-get-port P --lab-get-file F`: `F` at `/series.bin` by HTTP/3 `GET` on UDP `P`, one `Range` honoured, on a
quinn endpoint of its own built from the sessions' transport flags, its controller on the banner's `lab_get=` line
([`docs/transport/evidence/exact-frames-under-loss.md`](../docs/transport/evidence/exact-frames-under-loss.md) §5);
`--lab-get-root D` serves `D`'s files at their paths instead, `--lab-get-pace-ms` waits between a body's 64 KiB parts,
and `--lab-get-rows` writes each connection's client address at its start and each change, and each request
([`docs/transport/evidence/frames-over-http3.md`](../docs/transport/evidence/frames-over-http3.md)). One switch is for a
deployment, not the lab:
`WTPACS_READ_PATH=pool` takes the tile reader off its ring
([`docs/adr/disk-access.md`](../docs/adr/disk-access.md) §Flags).
