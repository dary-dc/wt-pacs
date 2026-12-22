# WASTE-DISK: what the server's disk side does for one reading session, against the least it could

Pre-registered 2026-12-22 by the session that runs it (the brief asks for a count, not an A/B: no arm is adopted
here). Harness: `lab/waste-disk/count.mjs` on `claude/waste-disk` at `9c2291a62`. Area: `server/src/media`, `common/` (the brief,
§The waste brief of `docs/queue-measure-2026-12-22.md`).

## The decision

Which disk-side costs of a session are needed and which are waste, to the function; each waste with a clear fix gets
a fix row and its review (at most three), each needed one its reason.

| outcome | leads to |
| --- | --- |
| every ratio ≤ 1.2, or above it and needed by a measured decision already in `docs/adr/disk-access.md` | no fix row; the page says why |
| a ratio > 1.2 the code makes and no decision needs, with a fix that changes only `server/src/media` or `common/` | a fix row and its review appended, adopted only by an interleaved run |
| a ratio > 1.2 the disk side pays for but another area causes (the client's asks, the link's queue) | named here with its numbers, handed to that area's row (WASTE-CLIENT, WASTE-TRANSPORT, SENT-BYTES), no disk fix |

## The floor (theory, derived from the bundle layout and the wire)

A session's frames are contiguous byte ranges of one file whose index the server must know. For a session that puts
`k` distinct frames on the wire:

| resource | floor | why |
| --- | --- | --- |
| frame bytes read | the bytes of the frames sent | a frame not sent need not be read |
| frame reads (syscalls), warm | 1 a frame | one call can return a whole frame |
| frame reads, cold | 1 a frame | the same; any probe before it is a design cost |
| copies of a frame | 1 (page cache → a buffer the sender owns) | `docs/adr/disk-access.md` §1 *Guarantee*: no memory mapping, so 1 is this design's floor; 0 needs `mmap`, ruled out there (§5) |
| thread hops, warm / cold | 0 / 0 with a ring, 1 with the pool | §1 items 1, 3, 4 |
| read-ahead advised and never sent | 0 bytes | |
| frames read and never sent | 0 | |
| open: bytes read before the first frame | 16 + 12·N (header and index) | the metadata section is the static host's, not the server's (`README.md` §The viewer on a DICOM series) |
| open: syscalls | 3 (`openat`, one read of header and index, `close`) | the header's size must be known first unless one read is sized past it |
| allocations a frame, after warm-up | 0 | `frame_pool.rs` reuses buffers |
| threads started a session | 0 | the blocking pool's threads outlive a session |

## The gestures and fixtures

The product's downloader (`client/transport/downloader.js`), driven as `scripts/perf_counts.mjs` drives it, acks
every frame as the page's consumer does (`client/transport/consumer.js` `#deliver`). One session each:

* **open**: want `[0]`, close on its arrival.
* **fill**: want the whole series in order.
* **scroll**: ask frame `i` once `i − 1` has arrived, through the series.
* **jump**: want the whole series; at a quarter arrived, want from three quarters in, less what the page holds.
* **stop**: want the whole series; close at a quarter arrived.

Two synthetic series packed by `pack-series`, metadata of the ingest's shape (`ingest/coded-frames/ingest.py`
`metadata`: display keys and one digest a frame, indent 1): **s164k**, 200 frames of 164 000 B (CT-like, window ≈
25.6 frames; metadata 4 988 B); **s2500k**, 24 frames of 2 500 000 B (past 2 MiB; metadata 939 B). Two caches:
**warm** (`--root`, the deploy's serving shape, page cache as it is) and **miss** (`--series --force-pool-reads`, the
store's lever; `--root` refuses it). Units (fixture × cache) in `lab/order.mjs` order, gestures in its order within a
unit, a server per unit; 3 rounds; one session at a time.

What is counted, by `strace -ff -ttt -y` of the server between a session's first message and 0.4 s after its close:
every call on the bundle's fd or path (and its bytes), `fadvise64` ranges, `io_uring_*`, `clone*`, `mmap`/`munmap`/
`brk`/`madvise`/`mremap` (whole process). On the client: frames the downloader handed on, frames and bytes on the
WebSocket. The server's own `session reads` line is kept with each row.

## Predictions (derived from the code; each refuted by a count outside it in any round)

| # | cell | prediction | from |
| --- | --- | --- | --- |
| P1 | fill, scroll, open; warm | frame reads = frames sent, all `preadv2(RWF_NOWAIT)`, frame bytes read = frame bytes sent (ratio 1.00) | `start_pooled`, `TileReader::begin` |
| P2 | same; miss | blocking `pread64` = frames sent, ratio 1.00; no probe (the lever skips it, so a real miss costs one `EAGAIN` probe more a frame: derived, not countable without eviction) | `FrameStore::force_pool_reads` |
| P3 | fill | `fadvise64` calls 29 (s164k) and 23 (s2500k); advised bytes never sent 0 | `FillReader::advise`, simulated |
| P4 | open (warm) | 8 calls on the bundle (2 `statx` of the path, `openat`, `statx` of the fd, `pread64` 16 B, `pread64` of the whole prefix, a 1 B probe, `close`); prefix bytes read 16 + 16 + 12·N + M: 7 420 B (s164k), 1 259 B (s2500k), ×3.07 and ×4.14 the floor | `series_tree.rs`, `read_layout`, `probe_nowait` |
| P5 | jump | every frame sent; frame reads > distinct frames sent by at least 1 (the fill's named frame, read ahead, dropped by `settle` when the next fill starts elsewhere, read again later) | `FillReader::settle` |
| P6 | stop | frames read and never sent ≥ 1 (the named frame); advised never sent ≤ 4 MiB + 1 MiB | `FillReader::read`, `advise` |
| P7 | every cell | `io_uring_setup` 0 (warm: every probe hits; miss: the lever turns the ring off) | `TileReader::new` |
| P8 | warm | `clone*` 0 a session; miss: ≤ 2 a session | tokio's blocking pool |

A count may also show what no prediction names; it is reported as found, not fitted.

## Limits, named before the run

Synthetic bytes, one host (4-vCPU cloud container, no GPU), loopback, one session at a time: nothing here is about
concurrent sessions or where the host saturates (not measured). Counts only, no time; `perf` is not installed, so CPU
is not counted. The ring's cold path is not reached (P7): its counts are the unit tests' (`read_path.rs`). The page
cache's own read-ahead (bytes the device read) is not observable without eviction, which CLAUDE.md forbids as a
lever. The WebSocket carries the same asks and the same planner and readers as QUIC (`transport/websocket.rs`
`sessions.pipeline`), so the disk counts are the product's; how far a fill runs ahead of the reader at a stop is
the link's queue, which differs between TCP and QUIC (named, not claimed for QUIC).

## Result (2026-12-22, counted after this page's push at `c40cae002`)

Runs: `lab/waste-disk/count.mjs` at `eb27d9b4e` (3 rounds, every cell; rows `lab/waste-disk/rows.jsonl`), and at
`d247fefd8` the stop cells again with 5 s after the close (`rows-stop-5s.jsonl`, 3 rounds each: an added check, not
pre-registered). Host: this 4-vCPU cloud container, kernel 6.18, loopback, one session at a time, far below
saturation (not measured). Every warm and miss cell but stop gave the same count in all three rounds. Values below are
round 0/1/2 where they differ. *The rows' `wire_frames` at `eb27d9b4e` is wrong (a frame is several 64 KiB messages);
frames on the wire are `wire_bytes ÷ (frame + 8)`, fixed in `d247fefd8`; no claim here uses the field.*

### Predictions against the counts

| # | verdict | counted |
| --- | --- | --- |
| P1 | holds | warm fill, scroll, open: frame reads = frames sent (200, 24, 1), all `preadv2(RWF_NOWAIT)`; frame bytes read ÷ sent 1.000 |
| P2 | holds | miss: blocking `pread64` = frames sent; ratio 1.000 |
| P3 | holds | fill: 29 and 23 `fadvise64`; advised and never sent 0 |
| P4 | holds | open: 8 calls on the bundle besides the frame's read; prefix bytes read 7 420 and 1 259 |
| P5 | holds | jump: 201 reads for 200 frames sent (s164k), 25 for 24 (s2500k): exactly the one dropped named frame |
| P6 | **refuted** (its bound) | stop: advised and never sent 3.7–21.7 MB, over the predicted ≤ 5.2 MB, because the fill ran on after the reader left (next table) |
| P7 | holds | `io_uring_setup` 0 in every row |
| P8 | holds | `clone*` 0 in every warm row, ≤ 1 in a miss row |

### The table: resource, floor, counted, ratio

| resource | floor | counted | ratio | needed or waste |
| --- | --- | --- | --- | --- |
| frame bytes read, open/fill/scroll | bytes sent | bytes sent | 1.00 | at the floor |
| frame bytes read, jump | 200 / 24 frames | 201 / 25 | 1.005 / 1.042 | waste under 1.2: `FillReader::settle` drops the named frame when the next fill starts elsewhere; no row (below the rule's 1.2) |
| frame bytes read, **stop** | frames the reader got (50–56 / 6) | s164k 1.29–2.30 warm, 1.06–1.60 miss; s2500k 1.67–2.17 | **up to 2.30** | **waste**: below |
| frame reads a frame, warm | 1 | 1 (`preadv2` hits whole) | 1.00 | at the floor |
| frame reads a frame, miss | 1 | 1 under the lever; 2 on a real miss (derived: an `EAGAIN` probe, then `pread64`) | 2 (derived) | needed: the probe keeps every hit on the executor with no hop (`docs/adr/disk-access.md` §1 item 1) |
| copies a frame | 1 | 1 (bytes read = bytes sent; `frame_pool::hand_off` gives quinn the buffer itself, its unit test) | 1.00 | at this design's floor; 0 needs `mmap`, ruled out (`disk-access.md` §5) |
| `fadvise64` a fill | 0 if the kernel's read-ahead sufficed | 29 / 23 | — | needed: measured, the kernel's window alone loses a walk of frames wider than it (`disk-access.md` §2 retracted claim, §9 row 260). A few calls past the end of the file advise nothing (derived: about 4 a full s164k fill); too small to act on |
| advised and never sent, fill and jump | 0 | 0 | — | at the floor. Derived, not counted: a fill run that ends before the series' end advises up to 4 MiB past it (`FillReader::advise` does not know the run's end); no reader waits on it and no byte crosses the wire, and the gestures here never end a run early, so nothing is acted on until a count of the viewer's runs shows them |
| open: calls on the bundle | 3 | 8 (2 `statx` of the path, `openat`, `statx` of the fd, `pread64` 16 B, `pread64` of the prefix, a 1 B probe, `close`) | 2.7 | waste in part: `SeriesTree::current` and `SeriesTree::open` each stat the path; `read_layout` reads the header twice; nothing done: five calls and a few kB once a series opens, beside 33–60 MB of frames, move nothing a reader or the server can feel |
| open: bytes before the first frame | 16 + 12·N (2 416 / 304) | 7 420 / 1 259 | 3.07 / 4.14 | waste in part: `read_layout` reads and copies the metadata section, which the server drops (`FrameStore::open` keeps only the index); nothing done, for the reason above |
| threads started a session | 0 | 0 warm, ≤ 1 miss | — | at the floor |
| `mmap` a session (whole process) | 0 a frame | 0–4 a session, none a frame | — | at the floor a frame |
| buffers held | 1 a frame in flight | fill 2, tile 4 (`named`, `in_flight` in the server's line) | 2 / 4 | needed: `disk-access.md` §1 items 2–3; idle sessions hold none (§9 row 255, measured) |

### The waste: a fill reads on after its reader has gone

Counted: at **stop** the server read 3–73 frames the reader never got (s164k), 4–7 (s2500k); of them 1–66 were read
**after** the client's close, and the 5 s check gives the same scale (0–36 after the close; the session then ended, its line logged).
Frame bytes read ÷ sent reached 2.30.

*Corrected 2026-12-22 (GOODBYE-ENDS-FILL, `docs/queue/GOODBYE-ENDS-FILL/page.md` §Result): the cause below is wrong for
the WebSocket. With the one-line fix the stop cells read as many frames after the close as before (0–61, 6 rounds
interleaved); a write after the peer's Close already fails in tungstenite, and the frames are read before the server
reads the Close, about 19 ms after the client's `close()` in a traced session. Kept as written:*

From the code: the WebSocket reader sees the client's Close and `forward` (`server/src/transport/server.rs`) returns
`Break` with no ask, by design ("`None`, the peer's goodbye, stops it with no ask, so the loop ends when it next
waits"). A fill never waits: `steps` polls with `asks.try_recv().ok()`, which reads a closed channel as "no ask", so the
fill reads and writes on until a write to the socket fails. `docs/WIRE.md` (*A goodbye is not an error*) calls that Close, and a FIN on the
control stream, a goodbye that ends the session. On QUIC a browser's `close()` reaches the reader as an error, which
the planner ends on at the next frame (`Command::Failed`); that the QUIC path is free of this is **theory**, not counted
here. The fix: the goodbye is an end, `Ok(None) => Command::EndSession` in `forward` (one line), or `steps` reading a
closed channel as an end. It gives the server back the disk reads and the bytes on the socket after a reader leaves
mid-fill over the WebSocket: up to 66 frames, 10.8 MB, in these cells; the reader sees nothing different. Risk: a client
that finishes its control stream right after asking and still wants the fill would lose it; `docs/WIRE.md` already
says that is a goodbye. Row **GOODBYE-ENDS-FILL** and its review are appended to the queue file.

Frames read before the close and never received (0–7) sat in the socket's buffers when the reader left: that is the
link's queue, not the disk's, and is the transport area's (handed to WASTE-TRANSPORT and SENT-BYTES).

### In plain words

For one reader, the server's disk side does almost exactly the least it can: every frame it sends it reads once, in
one call, copied once, with no thread hop when the frame is in memory, and it starts no thread and holds no buffer a
session does not need. The one real waste is at the end of a session: when a reader leaves in the middle of a fill
over the WebSocket, the server does not stop at the next frame, as its own wire contract says it should, but keeps
reading and sending until the socket refuses, which here was up to 66 frames (10.8 MB) of disk and network for a
reader who is gone. A one-line change fixes it and is queued with its review. Two small costs were found and left
alone because they cannot be felt: opening a series makes five more calls and reads a few kB more than it needs, and a
jump mid-fill reads one frame twice. All of this is on synthetic series, one session at a time, on one cloud
container, counted, not timed; nothing here says where a host saturates or how many sessions it holds.
