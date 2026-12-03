state: done
started: 2026-12-03 05:46 UTC
heartbeat: 2026-12-03 06:20 UTC
by: jnkQv9kf
outputs: PR 478 (claude/scroll-backlog 7163378a0 into claude/eval-release, draft, opened by this row), its §Review; docs/queue/SCROLL-BACKLOG-REVIEW/ (scroll-half.mjs, rows)
## Resume
Done. Not merged (B1 open). The fix loop is SCROLL-BACKLOG-FIX and -FIX-REVIEW, appended. The line doc on
`claude/scroll-backlog` was not updated: the push to the author's branch was refused to this session (push only your own
branch), so SCROLL-BACKLOG-FIX writes the review's line there. The merged tree was local only (merge commit fcb047c0b, not pushed).
## Result
1. PR 478 opened (draft, claude/scroll-backlog 7163378a0 into claude/eval-release); the review is in its body, §Review.
2. B1 (blocker, measured on the stand-in): at G = 1 the cache's read bound counts frames the wire still owes. So when part
   of the window is kept and its head is on the wire, the decoders idle. Kept frames 8-49 of 50, reader at 0, 5 pairs a cell, A/A within 3 ms:
   fill 976 -> 1048 ms (+7 %, 143 ms a decode), 1506 -> 1834 ms (+22 %, 300 ms), 2005 -> 2333 ms (+16 %, 400 ms); the first
   picture 432 -> 276, 905 -> 433, 1204 -> 532 ms. G 8 a tie. With every frame kept, none, or 25-49, 5-14 or 13-36 kept: a tie.
3. Checked and found sound: no frame lost (`unqueue` puts a still-wanted frame back in `order`), none asked twice (kept
   frames never asked; wire frames never dropped), a mid-group drop is always a suffix no decoder is chained into.
   The author's rows re-read: `read.txt` reproduced exactly.
4. Non-blockers N1-N4 in the PR body (O(N) per dispatch at G > 1; a re-entrant re-splice inside `pump`; the brief's 143 ms wire
   cells and the headless Chromium run not made; a randomized check that decides nothing).
5. Gate on the merged tree: every step green up to the decoders' rebuild (no Docker daemon here). The three absence checks after it ran by hand: OK.
Fixtures: the node stand-in only (fixed decode times; a wire of 100 ms a frame plus a 30 ms round trip; no OPFS read time;
no paint); 50 frames at dbts_b1's size; not a device.

For the owner: the change makes a fast scroll through kept slices stop where you stop, and that part holds. But it reads
kept slices only as fast as the decoders free up, and it counts slices still coming over the network as if they were
already waiting. So when you reopen a series you saw only part of, and the first slices must come over the network, the
decoders sit idle until those arrive. The kept slices are then decoded afterwards, not meanwhile. In the simulation the first picture comes
sooner (by a third to a half), but the whole window fills 7 to 22 % later. By the queue's rule a slowdown blocks, so it is
not merged. The fix row tries to keep both gains. If it cannot, you get the trade-off to decide. No owner decision yet.
