state: started
started: 2026-12-06 15:37 UTC
heartbeat: 2026-12-06 15:56 UTC
by: wYoAuSn2
outputs: claude/outage-withheld c4737b49c (669f65216 theory, c4737b49c fix + test + mutants + docs)
## Resume
Pushed: theory (669f65216), fix + tests + mutants + docs (c4737b49c). Running since 2026-12-06 15:43 UTC: the interleaved runs, ABBA (parent 1, fix 1,
fix 2, parent 2), cells O 10/60/300 and H1, on worktrees of 972b5fe3b (P) and c4737b49c (F) with lab/devices + lab/viewer/levers.js
from claude/device-round-mobile 6e3df3bbb, g1024 FRAMES=50 packed (82 006 814 B), Chrome for Testing 158.0.8127.88 headless.
If lost: rebuild per SURVIVAL-KIT-REVIEW.md §The rerun, then per step
  python3 lab/devices/survival.py loopback OUT_v --series g1024.sbnd --cells O,H1 --runs k   (Run.done skips runs already in OUT_v)
So far (raw pushed for run 1): parent O-60 40 withheld, fill not completed; fix O-60 back 8.4 s after the link, 0 withheld, completed;
H1 equal. F run 2 failed to start (port 4433 still held), re-run by a catch-up step; order is now P1 F1 P2 P3 F3 F2.
Then: rows to docs/client/evidence/raw/a-frame-lost-in-an-outage/ on claude/outage-withheld, the results section, the review row.
## Result
