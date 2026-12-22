state: done
started: 2026-12-22 16:31 UTC
heartbeat: 2026-12-22 16:49 UTC
by: JjqMpQuq
outputs: claude/cache-write-no-copy 196204a61, PR 638; ledger docs/queue/CACHE-WRITE-NO-COPY/page.md

## Resume

2026-12-22 16:48 UTC: rows pushed 52204a245 (copy gone, reopen 600 reads, downloader CPU not lower). Next: gate, results section in page, line doc, draft PR into claude/release-v0, done
2026-12-22 16:37 UTC: page pushed 3528279b0; fixture built at /tmp/cw (container-local); counted run /tmp/cw/run.sh (12 rounds, order ABABAABBBAAB) running. If lost: rebuild per page, rerun, then compare, gate, PR
2026-12-22 16:32 UTC: 9d922df42 on claude/cache-write-no-copy: two writes, test fails on parent (mutated). Next: interleaved count, parent 55da266aa vs fix, lab/waste-client from claude/waste-client; then gate, draft PR
2026-12-22 16:31 UTC: claimed. Next: the brief.

## Result

Done. `claude/cache-write-no-copy` at `196204a61`, draft PR 638 into `claude/release-v0`: `cache.js` `store` writes the bytes, then the 8-byte big-endian digest, on one writable; the file format unchanged. New test (format and no copy) fails on the parent, and on a little-endian mutant.
Interleaved run, page pushed first (`3528279b0`), rows `52204a245`, results `2eb976821`: `docs/queue/CACHE-WRITE-NO-COPY/page.md`. 12 rounds, no miss. Measured, cold: `cache.js` copies 1.0 → 0.0 of each coded byte; shown, filled, 600 cache reads on every reopen; downloader busy samples median 2 724.5 → 3 047.5 (ranges overlap), `store` inclusive 1 553.5 → 1 734.0 (above the parent in all six rounds).
Verdict by the registered rule: adopt; the CPU prediction (at or below the parent) failed. Fixture: one synthetic 600-frame 512² lossless HTJ2K series (158.2 MB), headless Chromium, 4-core container, loopback; shares between arms only. Digests made with the product's xxh3.js (the harness's vendored hasher absent here).
Gate not runnable here (the WASM transport client unbuilt); the cache and downloader tests and the comment budget pass; CI's run on PR 638 is the gate.
No new row: CACHE-WRITE-NO-COPY-REVIEW is queued and judges the trade.
In plain words: the cache used to build a new copy of every frame just to put an 8-byte checksum at its end, 158 MB of throwaway memory per first visit. Now it hands the frame and the checksum to the browser as two pieces. The copy is gone and nothing else changed: same files, same reopen. But the browser copies whatever it is given anyway (its standard says so), and the extra piece costs a second trip into the browser per frame, so on this machine the worker spent about 12 % more CPU, roughly 36 ms a visit. Less garbage, slightly more CPU.
Owner decision: keep the two writes (less garbage, about 60 µs more CPU a frame here) or revert to the one assembled write.
