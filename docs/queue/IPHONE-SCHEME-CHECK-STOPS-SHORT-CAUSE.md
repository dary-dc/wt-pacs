state: done
started: 2026-12-27 23:57 UTC
heartbeat: 2026-12-28 00:31 UTC
by: x5iwTYyT
outputs: claude/iphone-scheme-check-stall 94f45a5ed, PR 1084

## Resume

2026-12-28 00:29 UTC: Run 52192452484 read; results+verdict pushed 01ec13a03 (claude/iphone-scheme-check-stall). Next: append the fix row + review to the queue file, run the gate (--quick --no-browser), open the draft PR into claude/iphone-named-buffer-link via gh api, then ledger.py done.
2026-12-28 00:17 UTC: Run 52192452484 (f63dc6a3f): built, the visits running. Next: when completed, gh api repos/dary-dc/wt-pacs/actions/runs/52192452484/artifacts, fetch scheme-check-stall-ios27, read per the evidence page §Read.
2026-12-28 00:07 UTC: Logs read (ledger page.md §1, 03abf786f). Protocol pushed ac7176ed6, stamps+job f63dc6a3f on claude/iphone-scheme-check-stall; run 52192452484 in progress. Next: wait for it (gh api repos/dary-dc/wt-pacs/actions/runs/52192452484), fetch artifact scheme-check-stall-ios27, read per docs/app/evidence/scheme-check-stops-short.md §Read; analysis scripts in the session scratchpad (sess.py, gaps.py) are re-creatable from page.md.
2026-12-28 00:00 UTC: Reading: the three stalled visits' relay.log (artifacts 18002587687, 18006467855, 18005725996) per session against client/transport/downloader.js watch()/resume() and lab/viewer/hooks.js's 60 s give-up; next the server's raw-QUIC send path (server/src/transport/server.rs). Nothing pushed yet.
2026-12-27 23:57 UTC: claimed. Next: the brief.

## Result

Cause found (behaviour only, iOS 27.2 simulator on one `xcode-27` runner; `docs/app/evidence/scheme-check-stops-short.md` on `claude/iphone-scheme-check-stall`, draft PR 1084 into `claude/iphone-named-buffer-link`; page `docs/queue/IPHONE-SCHEME-CHECK-STOPS-SHORT-CAUSE/page.md`).
The stalled visits' relay logs (three runs) put the wait upstream of the relay; a CI job with stamps (run 52192452484 at `f63dc6a3f`, protocol pushed first at `ac7176ed6`) stopped short in 2 of 3 visits (21, 18 of 56).
Measured: the page's asks reached the carrier within 4 ms (182 of 182); 0 packets lost, 0 UDP drops; the runner at 164–281 % of its 3 cores in every sample; the server's bytes about 0.2 MB/s with RTT 100–260 ms on loopback in the slow sessions.
Cause: the loopback relay hands the page a frame only once its whole 1.2 MB envelope is read, so under that rate the page's 3 s stall rule closes sessions whose bytes are moving and asks each frame again from its first byte, until the check's 60 s ends (1.11–1.23× bytes sent for each byte kept; *corrected 2026-12-28 by IPHONE-SCHEME-CHECK-STOPS-SHORT-CAUSE-FIX:* 1.14× and 1.19×, each path session counted in the visit it started in, against the control's 1.04×).
Action: RELAY-BYTES-AS-THEY-LAND and its review appended (the relay, standing in for the app's native part, passes bytes on as they land, one frame at a time). The saturation is the runner's: no product fix (*withdrawn 2026-12-28 by IPHONE-SCHEME-CHECK-STOPS-SHORT-CAUSE-FIX:* the control ran at the same load; why the bytes slow is read from the server's write times there).
Not settled: one 12.9 s ask wait in run 52171714477 (not seen again); the server's own write times (its log level override hid them).
Gate: stops at its prerequisites here (no WASM pkg); comment budget and line-doc size run alone, pass; CI's gate not run.

In plain words: on the busy test machine the server's data arrives slowly, and the stand-in for the app's native part waits for each whole picture before passing any of it on; the page sees nothing for 3 s, thinks the connection is dead, hangs up and starts that picture again, and runs out of its minute. The fix is to pass the data on as it arrives, so the page sees it moving.
