state: done
started: 2026-12-03 03:47 UTC
heartbeat: 2026-12-03 04:56 UTC
by: mtv7jU3Q
outputs: claude/scroll-backlog 7163378a0 (from claude/eval-release b390ad038), no PR: refused to this session, its body in docs/queue/SCROLL-BACKLOG/pr-body.md; docs/queue/SCROLL-BACKLOG/ (scroll.mjs, read.py, rows/, read.txt, gate.log)
## Resume
Done. Nothing more is owed by this row but the draft PR, which this session was refused (the GitHub tool the prompt
names is not available here and the REST call was denied): open it from `pr-body.md` (head claude/scroll-backlog, base
claude/eval-release, draft). SCROLL-BACKLOG-REVIEW is due (a session that wrote none of this): `git diff
b390ad038..7163378a0`, the tests and their mutants, the stand-in again, the gate on the merged tree; merge only before
RELEASE-REVIEW's claim (Amendment 8).
## Result
1. `downloader.js`'s `serveKept`: at G = 1 the cache read no further ahead than the decoders take; a frame read for a
   want and not yet with a decoder leaves the queue once outside the want's next frames (bytes kept, still owed if
   wanted); the queue in the want's order. Wire frames, asked frames, begun groups untouched.
2. Tests S1-S5, S7-S9; 13 mutants, each failing a test; the parent fails S1-S4.
3. Timed on a node stand-in (the real controller and downloader, 3 decoders at a fixed time, 50 frames, a 15-frame
   window), parent against this with an A/A, 3 pairs, 6 cells: no slowdown anywhere; at 10 decodes/s and a 25/s
   scroll the last picture 2.00 -> 0.76 s (G 1), 1.18-1.68 -> 0.86-1.36 s (G 8). Measured on the stand-in.
4. The bound at every G slowed the G 8 fill 13 % on the stand-in, so it is G 1 only (cache-plan.md 11.16).
5. At 21 decodes/s (the brief's phone rate) no backlog forms and it is a tie: the phone's stall is matched only near
   10/s, so it is not yet explained (derived). The device round's G-scroll cell decides.
6. Gate OK in 278 s on 7163378a0, decoders' rebuild skipped (Docker Hub 429). Not done: a headless-Chromium run with a
   slowed decoder. Fixtures: none real; the stand-in's limits are in 11.16.

For the owner: when you scroll faster than the phone can decode, frames it read from the cache for places you had
already left still went to the decoders, so the picture where you stopped came late. Now the downloader reads from the
cache only as far ahead as the decoders can take, drops a queued frame you have left (it stays in the cache), and puts
the frame you are on first. In a simulation with decoders at half the phone's assumed speed, the last picture comes
about 2.6 times sooner; at the assumed speed nothing changes, and nothing got slower. Whether it fixes the phone's stall
is the device round's call. No owner decision.
