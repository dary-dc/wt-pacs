state: done
started: 2026-12-22 02:15 UTC
heartbeat: 2026-12-22 02:26 UTC
by: sXXv4XXd
outputs: claude/short-transfer-gap 112f620d0, draft PR 610 (updated)

## Resume

2026-12-22 02:24 UTC: results pushed 112f620d0: cold S0 ties WP; verdict, plain words, frame 0, m1, m2, design.md and transport line corrected. Next: gate --quick --no-browser, PR 610 body, done
2026-12-22 02:22 UTC: stage 4 rows pushed 626dea23b: S0/W-1 -5.4 %, S0/WP-1 -0.5 %, S/S0-1 -13.2 %, 1 void (no timing entry). Next: traced pass (NETLOG, S and S0, 3 rounds) -> rows/traced/bursts-cold.txt; then verdict, m1, m2, design line, transport line
2026-12-22 02:20 UTC: stage 4 (S0, a cold S) pre-registered at 19b26a075 before its first row; rig rebuilt in /tmp/rig (lost with the container: nginx 1.29.8 from nginx.org, build.sh, netns lab, relay per the page). Next: stage 4, 21 rounds W,S,S0,WP,WIP -> lab/short-transfer-gap/rows/stage4-2026-12-22.jsonl; traced pass; then the verdict corrected in place
2026-12-22 02:15 UTC: claimed. Next: the brief.

## Result

1. **B1 closed, measured**: stage 4 pre-registered at `19b26a075` before its first row (S0: nginx's GET as the first request of a fresh connection, page from another origin, timed from the handshake's end; void if the connection was reused, mutant checked). W, S, S0, WP, WIP interleaved, 21 rounds, rows `626dea23b`, one void (S0 r19, no timing entry).
2. S0 ÷ W − 1 **−5.4 % [−5.7, −5.2]**; S0 ÷ WP − 1 **−0.5 % [−0.5, −0.3]** (ties: the pacer closes it by the rule); S ÷ S0 − 1 −13.2 %; WIP ÷ S0 − 1 −14.0 %. Every stage-4 prediction held (not blind: a 3-check pilot preceded the section, stated).
3. Net log: a cold nginx starts at 12 kB and takes six round trips, as W (source: nginx 1.29.8's 12 000 B, no growth while idle). The 13 % rest of the first gap was the page-warmed connection.
4. Verdict, plain words, frame 0 (m1: WB 168 ms refutes the prediction, WP −21 ms; S0's frame 0 = S's), "size, not shape" (m2), design.md's and the transport line's entries corrected in place at `112f620d0`; harness change in run.mjs/page for S0 only.
5. Fixtures: one namespace, 4-core cloud container, userspace relay 120 ms / 50 Mbit/s / 500 datagrams, no loss (relay: 0 lost, 0 overflowed); headless Chromium; one 467 kB AV1 series; load ≤ 0.7. Gate stops at prerequisites here (no WASM pkg); links (3 pre-existing), comment budget, personal paths, lab-absent pass. PR 610 body updated.

**For the owner, in plain words**: against an ordinary HTTP/3 server meeting a browser for the first time, our server is about 5 % (40 ms) slower on half a megabyte, and all of it is our even pacing of packets; both start with the same 12 kB. The larger 18 % gap seen first came from nginx reusing a connection its page had already warmed. Whether to turn pacing off or start larger (T2) is your call; pacing may protect shallow buffers, untested here.
