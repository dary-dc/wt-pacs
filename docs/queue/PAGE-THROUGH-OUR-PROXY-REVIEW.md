state: done
started: 2026-12-25 19:17 UTC
heartbeat: 2026-12-25 19:22 UTC
by: 3omE6Ebd
outputs: claude/work-ledger, docs/queue/PAGE-THROUGH-OUR-PROXY-REVIEW/findings.md at 55056d552; reviewed claude/page-through-our-proxy 73e4a6300, PR 909

## Plan

Blind review of PAGE-THROUGH-OUR-PROXY (branch claude/page-through-our-proxy 73e4a6300, PR 909), by §Reviews, findings in
docs/queue/PAGE-THROUGH-OUR-PROXY-REVIEW/findings.md here; not merged.
1. Protocol 950087f4f pushed before each counted run: the runs' head commits and start times against the push.
2. Rows are what the page says: recompute both tables and the bullets from rows.jsonl and the logs.
3. The server's side: from nginx's and series-server's logs and the relay's server-end log, which address each
   WebSocket upgrade and WebTransport session came from (relay vs reader).
4. Reach another host through the server end: build lab/page-relay, run both ends here, try a CONNECT to another
   target, a raw QUIC client speaking to the server end, and a stream that names another address; read the code for it.
5. Mutants redone in reading (alter, unused) and one run of alter here if the relay runs on loopback.
6. Code: nothing outside the brief changed; the simpler form looked for; any arm below its best.
Ends "ready to merge: branch, commit" or fix rows (PAGE-THROUGH-OUR-PROXY-FIX and its review).

## Resume

2026-12-25 19:22 UTC: findings at 55056d552 (B1, m1-m4), FIX and FIX-REVIEW appended; next: ledger.py done --state done
2026-12-25 19:17 UTC: claimed. Next: the brief.

## Result

done: blind review of claude/page-through-our-proxy 73e4a6300 (PR 909), not merged; one blocker, PAGE-THROUGH-OUR-PROXY-FIX and its review appended; docs/queue/PAGE-THROUGH-OUR-PROXY-REVIEW/findings.md.
Held: protocol 950087f4f pushed before the first run (16:52 vs 16:55), amendment 1b33a95d0 before its run; both tables recomputed from rows.jsonl and match; sources verbatim at Chromium 162.0.8239.1 and WebKit d8e21fca; the alter mutant redone locally; workflow by the CI rule.
Server's side (measured, committed logs): by address the fixture cannot tell, since nginx saw 172.18.0.1 for direct and relayed readers alike; by time and bytes it can: nginx's 6 WebSocket upgrades each close in the second a ~103.04 MB relay stream closes; on iOS the alter mutant's 4 tunnels are series-server's 4 BadRecordMac ends.
Another host (measured here, both ends on loopback): not reached. Other host:port, raw target and case variant get 403, absolute GET gets 405, stream index 1 and 2 get "no such target". But the server end authenticates no client: our own phone end with its own origin list reached the target.
B1: three lines of the page say otherwise (server saw 127.0.0.1; "no address crosses the wire"; "exposure is the port's own", false for the iOS run's loopback target). m1-m4 minors, folded into the fix.
Fixtures: one emulator image (WebView 133), one iOS 26.5 simulator, loopback links, behaviour only; probe on a cloud container's loopback.
For the owner: the trial's verdict stands (the page untouched runs exact through our connection on Android; on iOS once the page takes its WebSocket). What needs correcting is the safety line of its price: the relay end next to the server lets anyone in who reaches it, though only to the one port it was started with. A real build would need a token or client certificate there.
