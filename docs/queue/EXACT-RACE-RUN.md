state: started
started: 2026-12-06 03:11 UTC
heartbeat: 2026-12-06 04:35 UTC
by: YpsAfDFB
outputs: claude/exact-race-run: pre-registration 78f36efff, race.py e055cbf05, rows race-*-1206; loss cell stopped 02c58bd8e
## Resume

Cells 1, 2 done. Cell 3 (1 % loss) stopped at 04:31: C at its best failed 10 of 10 loads: the downloader's stall watchdog
(no byte for 3 s, client/transport/downloader.js deadlines.stallMs) re-dials the view's session, which in the lab C is the
shared one, and the guest's BroadcastChannel is not re-attached (lab/exact-race/one-session.ts); the relay's log shows the
page closing (code 0) ~22 s in, the re-dialled session idle to its 30 s timeout. The build's fault, not C's; the 103 Mbit/s
loss cell is skipped for the same reason. Running since 04:36: the 103 Mbit/s check, then cells 4, 6, 7, 8.
Resume: rerun only cells with no summary (README §The race); then race.py over race-*-1206.jsonl, results, verdict.
