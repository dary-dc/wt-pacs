state: done
started: 2026-12-23 16:57 UTC
heartbeat: 2026-12-23 18:16 UTC
by: 2a4ke75B
outputs: claude/native-first-version-trial dc65f17f8, draft PR 768 into claude/native-first-version

## Resume

2026-12-23 18:15 UTC: results pushed e46f069fa (P3-P5 hold, P1 and P2 formula refuted). Next: gate log, append fix rows (nearby depth; new-connection transfer) + reviews to the queue file, draft PR into claude/native-first-version, done.
2026-12-23 18:01 UTC: run 51394052771 still in its cells step at 18:01. Next as above.
2026-12-23 17:36 UTC: run 51394052771 in its cells step (17:36). Next as above: artifact -> rows, read, results, PR.
2026-12-23 17:26 UTC: page pushed 26e830e4a before any counted run; workflow a748d1a71 run 51394052771 in progress. Next: when done, gh api .../actions/runs/51394052771/artifacts -> download zip, commit rows to lab/switch-client/rows/2026-12-23-first-version/ (no key.pem), read P1-P5 with first_version_rows.py, results in first-version-trial.md §5, design.md lines, line doc, draft PR into claude/native-first-version.
2026-12-23 17:21 UTC: client + driver pushed (53ef2a813), dry run unshaped passes. Next: first_version_rows.py, page, workflow.
2026-12-23 17:09 UTC: client build pushed (reader, jump, half switch, plain-reconnect, MBB dial off loop; each mutated). Next: driver lab/switch-client/first_version.py (netem R80/20Mbit, S 0.2, dead path), page, workflow.
2026-12-23 16:58 UTC: claimed; branch claude/native-first-version-trial from claude/native-first-version 377388818 (local only). Next: read lab/switch-client, build §5's list.
2026-12-23 16:57 UTC: claimed. Next: the brief.

## Result

Done 2026-12-23. §5 of first-version.md run as written in emulation (one GitHub runner, R 80 ms, 20 Mbit/s, no loss, 607 kB synthetic frames, D_rt 1-2 ms), page pushed before the run (26e830e4a), run 51394052771 at a748d1a71, 216 runs, 0 misses, host under 25 % busy.
Built in lab/switch-client, each piece mutated once: make-before-break's dial off the loop, a reader holding k ahead with scheduled due times, a jump, a switch at half a frame, the plain-reconnect arm, an in_flight row; driver first_version.py, reading first_version_rows.py (+ test in the gate).
P3 holds (make-before-break 0.08 s ahead of the move on B-jump, 12/12). P4 holds: make-before-break 0.44-0.62 s ahead of plain reconnect on B-jump, no late frame on B-dead (new connection ready at 1.083 s as derived) where plain shows 0.56-1.42 s: make-before-break stays. P5 holds.
P1 refuted in W-read: with k = 1, a frame owed at Wi-Fi lost was late in 2 of 12 rounds (make-before-break, up to 0.28 s). P2's formula refuted: the move leads W-jump by 0.10-0.37 s, over 100 ms in 11 of 12 rounds, 3x the predicted dX, because a new connection's whole frame takes 0.40-0.66 s (bimodal; link rate gives 0.32 s).
Loser checked: 0-RTT refused by the product's server (no early-data ticket), so the reconnect ran at its best.
Appended: NATIVE-NEW-CONNECTION-TRANSFER-FIX and NATIVE-NEARBY-DEPTH, each with its review. design.md §First version and §Open 2 moved; line doc updated.
Gate: gate.sh stops at its prerequisites here (no WASM build); switch-client tests, row-reading tests, comment budget, line-doc sizes run and pass (gate.log).
In plain words: keeping the old connection while the new one opens is clearly worth it; on a sudden Wi-Fi loss, moving the connection beat reconnecting by about a third of a second on a jump, three times the prediction, and one image held ahead was sometimes not enough.
Owner decision: P2 puts §4's choice to you, build the move or resume a half-received frame by offset; nearby's depth follows its own row.
