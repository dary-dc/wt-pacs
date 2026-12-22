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
