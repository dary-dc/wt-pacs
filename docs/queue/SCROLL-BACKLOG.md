state: started
started: 2026-12-03 03:47 UTC
heartbeat: 2026-12-03 04:24 UTC
by: mtv7jU3Q
outputs: claude/scroll-backlog (from claude/eval-release)
## Resume
Done: claude/scroll-backlog ba074bd67: serveKept in client/transport/downloader.js (at G = 1 the cache read no further
ahead than the decoders take; a frame read for a want and not yet with a decoder leaves the queue once outside the
want's next frames, its bytes kept, still owed if wanted; the queue in the want's order); tests S1-S5, S7-S9, every
mutant killed. The stand-in (scroll.mjs, read.py here) found the bound slowing the fill at G = 8 (+13 %), so the bound
is G = 1 only; final rows running in /tmp (6 cells, 3 pairs). Next: rows here, cache-plan.md 11.16, client.md, the
gate, the PR into claude/eval-release. Commands: DECODE_MS=143|300 node scroll.mjs <parent> <branch> rows.jsonl 3 1|8 cache|wire; python3 read.py rows/*.jsonl
## Result
