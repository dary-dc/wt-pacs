state: done
started: 2026-12-25 23:39 UTC
heartbeat: 2026-12-25 23:49 UTC
by: h8V4YUng
outputs: docs/queue/SITTING-B1-READING/ on claude/work-ledger, 3ac5a8530; no PR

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

Done, a reading of the committed rows, nothing run: `docs/queue/SITTING-B1-READING/page.md`, its readers `read.py` and `notice.py` with their output (they import the driver's `void`, `around_loss`, `page_clock` and reproduce the sitting's figures to the ms). Neither definition pre-registered.
Recovery (one phone, Chrome Beta 161, one series of 464 kB frames, one evening): the first rise of `view.bytes` (56 ms, 5–90) is read before the page has any network in 24 of 24 and before the old session's end in 22: the old path's last frame (derived from the code and the breaks). Chosen: the next rise, 1552 ms (863–3662) nearby, 1560 (1016–2782) on demand, upper bounds by up to one 125 ms poll, ±68 ms for the loss. No row shows the new connection itself (no dial in the report, no server log).
`D_os`: "to 52" is AOSP's no-service sentinel (`UNREACHABLE_NET_ID = 52`, Connectivity main 2519a7873, quoted) for other apps' per-app requests; the own-request line is the decision: 0.018 s (0.011–0.049), k = 1 over the whole range; from "to 52" k = 2 for 3 of 28.
Where the 1.55 s goes: OS to app 0.19 s (measured); page hears 37 ms (27–50, ±33) after the app; the old session closed before the network in 23 of 24; from the page's notice to the next frame 1.28 s (0.59–3.37), its split unknown. Field for next time: a `dial` record per dial (start, end, outcome) beside the server's session log.
Acted on: 1 of 24 sessions stayed open dead and the page waited the 3 s stall (2.9 s lost): SILENT-SESSION-AT-A-MOVE and its review appended. Gestures that still feel the recovery: on demand, a jump, cine, a loss before the window arrived; two cells proposed, not run.
For the owner: on a Wi-Fi loss the browser's next picture came about 1.5 s later; 0.2 s is the phone switching, most of the rest the reconnection, which the page should time next sitting. A reader at a normal pace never felt it.
