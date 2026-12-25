state: started
started: 2026-12-25 23:39 UTC
heartbeat: 2026-12-25 23:47 UTC
by: h8V4YUng
outputs: (none yet)

## Plan

Decided by the brief: a reading of committed rows only, the page `docs/queue/SITTING-B1-READING/page.md` on the ledger; nothing run, no product change.
1. Recovery: from the client's code, list what can raise `view.bytes` within 0.2 s of the loss (bytes already in the browser's buffers on the old
   session; a new session's first frame). From the rows, whether any field shows the new session (a dial, a session id, a frame not owed). Choose the
   definition by what the number is for, give both; recompute medians and ranges from the raw rows with the 125 ms poll error.
2. `D_os`: what "to 52" is, from AOSP's ConnectivityService sources quoted verbatim with revision; which line starts the reader's wait; `k` for both
   anchors and the one-or-two-frames rule over the whole range.
3. Where the 1.55 s goes: OS notice, page notice, wait before dial, dial, first frame, each measured/derived/theory/unknown, the next field named.
4. The 12-25 22:10 additions: what proves the new path, the native arms' same end, the moment each reader can see, gestures where recovery is felt.
Checked by recomputing every number from the committed rows with a script kept beside the page.

## Resume

2026-12-25 23:47 UTC: read.py and notice.py pushed with their output (sitting's 1552/1560 reproduced); next: page.md from read.txt, notice.txt and AOSP's ConnectivityService (Connectivity 2519a7873), then a fix row for the silent session
2026-12-25 23:39 UTC: claimed. Next: the brief.

## Result
