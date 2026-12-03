state: started
started: 2026-12-03 03:47 UTC
heartbeat: 2026-12-03 04:01 UTC
by: mtv7jU3Q
outputs: claude/scroll-backlog (from claude/eval-release)
## Resume
Done: claude/scroll-backlog 9ad246054, the fix in client/transport/downloader.js (serveKept: the cache read no further
ahead than the decoders take, a frame read for a want the reader left dropped from the queue, its bytes kept; the queue
sorted by the want), tests S1-S9 in downloader.test.mjs, each mutated (every mutant killed). Next: the timing in headless
Chromium with a slowed decoder (G 1, G 8, scrolls at 5, 9.4, 25 slices a second, from the cache and from the wire,
parent against fix, with an A/A), cache-plan.md 11.16, the gate, the PR, the review row exists (SCROLL-BACKLOG-REVIEW).
Commands: node client/transport/downloader.test.mjs; scripts/gate.sh
## Result
