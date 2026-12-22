state: started
started: 2026-12-22 15:29 UTC
heartbeat: 2026-12-22 15:38 UTC
by: KeYwgSXH
outputs: claude/waste-disk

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
