state: done
started: 2026-12-22 15:29 UTC
heartbeat: 2026-12-22 15:43 UTC
by: KeYwgSXH
outputs: claude/waste-disk b11678b9c; docs/queue/WASTE-DISK/page.md (ledger dfda6ca9e); no PR

## Plan

Decided by the brief: area DISK (`server/src/media`, `common/`), theory first, then counts on the product, one table.
1. Theory floor per gesture (open, scroll, jump, fill, stop) for one session: reads, bytes read, syscalls, copies,
   thread hops, advised bytes never sent, buffers held; derived from the bundle layout, not measured.
2. Page `docs/queue/WASTE-DISK/page.md` on `claude/waste-disk`: the decision, outcomes, predictions per cell, what
   refutes them; pushed before the first counted run, its commit cited.
3. Counts: the release server (default features, `--root`) under `strace -f`, driven by the product's downloader
   (`client/transport/downloader.js`, as `scripts/perf_counts.mjs` does) on synthetic series of two frame sizes;
   warm (page cache) and the forced-miss lever; arms interleaved in a seeded order, three rounds. Rows committed raw.
4. Ratio > 1.2 explained from the code to the function: needed (why, citing `docs/adr/disk-access.md` where it
   already does) or waste (fix, gain, risk). At most three fix rows and their reviews appended to the queue file.
Simplest first: counts by strace alone; perf is not installed here, so CPU is not counted (named as a limit).

## Resume

2026-12-22 15:38 UTC: test
2026-12-22 15:36 UTC: 2026-12-22 16:25 UTC: page pushed c40cae002 (before any counted run); harness on claude/waste-disk. Next: node lab/waste-disk/count.mjs --rounds 3 --out lab/waste-disk/rows.jsonl (on claude/waste-disk, after cargo build --release -p series-server -p pack-series --features series-server/lab-levers and client/transport/ts/build.sh), commit rows, then the table.
2026-12-22 15:29 UTC: claimed. Next: the brief.

## Result

Counted, not timed (strace of the release server, the product's downloader over the WebSocket, 3 rounds, seeded order),
page pushed first at c40cae002; result and table in docs/queue/WASTE-DISK/page.md §Result; rows on claude/waste-disk.
At the floor: every frame sent is read once (ratio 1.00), copied once, no hop when warm; 29/23 fadvise a fill (needed,
disk-access.md); no thread or buffer a session does not need. 7 of 8 predictions held; P6's bound was refuted.
Waste found: a fill reads and sends on after a WebSocket reader's Close (`forward`/`steps` in transport/server.rs read
the goodbye as "no ask"): 1-66 frames (up to 10.8 MB) read after the close, bytes read / sent up to 2.30 at stop.
Fix row GOODBYE-ENDS-FILL and its review appended (one line; interleaved stop counts decide it). QUIC: theory only.
Left alone, with why: open makes 8 calls where 3 do and reads 3-4x the index (the metadata, dropped); a jump reads one
frame twice (ratio 1.005/1.042). Bytes left in socket buffers at a stop go to the transport rows.
Limits: synthetic series (200 x 164 kB, 24 x 2.5 MB), one 4-vCPU container, loopback, one session at a time, no CPU
counted (no perf), the ring's cold path not reached, no eviction. Gate not run: wasm-pack is not installed here
(prerequisite step, client/transport/wasm/build.sh); comment budget ok; the row changes no product code.
In plain words: the server's disk side already does nearly the least one reader needs; the one waste is that a reader
leaving mid-fill over the WebSocket keeps the server reading and sending until the socket refuses. A one-line fix is queued.
