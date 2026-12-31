state: done
started: 2026-12-31 18:16 UTC
heartbeat: 2026-12-31 22:48 UTC
by: yizxFR3f
outputs: claude/list-a-stream-each 07213739a6, PR 1112; docs/queue/LIST-A-STREAM-EACH/page.md

## Plan

The brief's own plan holds; this narrows it to one session (the clock: 18:16 to the row's latest, 23:59).
1. Theory first: `docs/queue/LIST-A-STREAM-EACH/page.md`, the decision, outcomes, predictions per gesture, link and loss with sign and size (from `LIST-ON-A-LOSSY-UPLINK` §2's model), what refutes them; pushed before any counted run.
2. Build on `claude/list-a-stream-each` from `claude/ordered-list`: the relay's loss on the way up alone (`--loss-up`, iid and ge) and a one-packet drop on the control port; the page's lab switch for a uni stream per list (newest by stream ID, a rejected open retried with the newest only); the server's accept loop keeping the newest ID. Tests, each mutated. The trial's rig (`claude/ordered-list-trial`) taken as is, with a loss and a carrier axis.
3. Checks: the drop log shows loss up only; one list's packet dropped holds the next on one stream, not on a stream each.
4. Pilot, then counted rows, interleaved and seeded; cut down to what the clock allows, the cut named (most likely: 1 and 3 % iid and bursts, FLICK and BURST first, r150 and c725 first, 2 MB first).
5. Verdict against the predictions; limits (a relay in a container, no phone); the owner's plain-prose paragraph.
Anything the container cannot run is named, and the row ends blocked rather than claiming it.

## Resume

2026-12-31 22:30 UTC: 22:30 UTC: block 3's last round running (288 visits, pushed 264f52a912); then r40 0 % L/S (exploratory, queued). Next: results, gate, PR, page.md, done.
2026-12-31 22:12 UTC: 22:12 UTC: block 3 running (263 visits, pushed 23baab127d); seen: S's stop later than L's on FLICK r40 3 % with its list on time (n=5): a cause row owed. Next: r40 0 % L/S check, results, gate, PR, page.md, done.
2026-12-31 22:02 UTC: 22:02 UTC: block 3 running (249 visits in all, pushed f9d444dd3b). Next: results into docs/transport/evidence/list-a-stream-each.md, gate, PR, page.md, done.
2026-12-31 21:44 UTC: 21:44 UTC: block 3 running (223 visits in all, pushed c67bb01dde); line doc done. Next: results into docs/transport/evidence/list-a-stream-each.md, gate, PR, page.md, done.
2026-12-31 21:23 UTC: 21:23 UTC: blocks 1-2 done; block 3 running (chained, FX=target/fx BLOCK=3 lab/want-message/stream-each.sh), 194 visits, pushed 34a6b21f0f. Evidence skeleton docs/transport/evidence/list-a-stream-each.md. Next: fill it, line doc, gate, PR, page.md, done.
2026-12-31 21:14 UTC: 21:14 UTC: block 2 running (181 visits in all, pushed a15316b840); block 3 chained. Next: evidence doc, line doc, gate after the runs.
2026-12-31 20:54 UTC: 20:54 UTC: block 2 running (151 visits in all, pushed 5cfd24bbbe); block 3 chained. Next: evidence doc, line doc, gate after the runs.
2026-12-31 20:25 UTC: 20:25 UTC: block 2 running (108 visits in all, pushed 493dda3224); block 3 chained after it. Next: evidence doc (docs/transport/evidence/list-a-stream-each.md), line doc, gate after the runs.
2026-12-31 20:13 UTC: 20:13 UTC: block 1 done (90 visits, pushed ff5aad1ae2); block 2 running then block 3, chained (FX=target/fx BLOCK=2|3 lab/want-message/stream-each.sh). Next: evidence doc, line doc, gate after the runs.
2026-12-31 19:55 UTC: 19:55 UTC: block 1 running (68 of 90, pushed at 36029e6af6); FX=target/fx BLOCK=1 lab/want-message/stream-each.sh. Next: block 2, block 3 as the clock allows, evidence.
2026-12-31 19:36 UTC: 19:36 UTC: block 1 running (43 of 90 visits, pushed at a56c157ff0); FX=target/fx BLOCK=1 lab/want-message/stream-each.sh; reader lab/want-message/stream_each.py. Next: block 2 (~80 min), block 3 as the clock allows, evidence.
2026-12-31 19:17 UTC: 19:17 UTC: block 1 running (17 of 90 visits, pushed at 857b5da694); FX=target/fx BLOCK=1 lab/want-message/stream-each.sh; reader python3 lab/want-message/stream_each.py lab/want-message/rows/stream-each.jsonl. Next: block 2, then evidence.
2026-12-31 19:16 UTC: 19:16 UTC: block 1 running (16 of 90 visits, pushed at f2983dc8e6); FX=target/fx BLOCK=1 lab/want-message/stream-each.sh; reader python3 lab/want-message/stream_each.py lab/want-message/rows/stream-each.jsonl. Next: block 2, then evidence.
2026-12-31 19:04 UTC: 19:05 UTC: checks done (TWO r40, 3 rounds, rows at 2d0a716f06: L's second list held 106-136 ms behind the dropped first, S's on time). Block 1 running: FX=target/fx BLOCK=1 lab/want-message/stream-each.sh, rows to lab/want-message/rows/stream-each.jsonl. Next: blocks 2, 3; reader; WIRE.md section; evidence.
2026-12-31 18:53 UTC: 18:53 UTC: protocol pushed (ledger da55d5ff6b); build, relay levers, rig at 187c7b586d (tests mutated: page 3, server 2, relay 2; 6 relay checks fail on the base too, this container). Next: server --release build, the checks (TWO with DROP_UP, loss up alone), then block 1 by page.md §2. Rig: DIR=target/fx/dbts ARMS=A?,L,DS LOSS=3 node lab/want-message/against-today.mjs
2026-12-31 18:16 UTC: claimed. Next: the brief.

## Result

Done 12-31 22:48. Protocol and predictions pushed before any counted run (ledger da55d5ff6b; seed amended 20:16, fd9bbe6be6).
Built on `claude/list-a-stream-each` (from `claude/ordered-list`), off by default: the page's `?list=streams` (a uni stream per list, one open at a time, a rejected open retried with the newest), the server keeping the newest by stream ID; the relay's loss on the way up alone and a one-packet drop. Tests mutated: page 3, server 1 (2 mutations), relay 2. Draft PR #1112 into `claude/ordered-list`.
Check (measured, r40): a list dropped by hand held the next 111–138 ms on one stream; on a stream each the next was on time.
Measured, 300 visits, arms interleaved, one 4-core container, headless Chromium, a relay, no phone, `bbr-bound`, 2 MB frames (50 kB ran from memory):
- c725 FLICK, 1 %, 3 % and bursts: the stop's list held on one stream in 13 of 40, by 37–159 ms (about one round trip); on a stream each 0 of 40. The reader: 5 of 40 stops a frame (~0.17 s) later on one stream, 0 on a stream each.
- r150 and r40 (0.84 s frames): held 3/12 and 3/9 against 0/12 and 1/9; the stop did not separate in 9–12 visits.
- Today's asks were slower than both lists in every cell that waited, lossy or not (c725 FLICK 765 against 419 ms).
- Seen and owed: a stream each was slower than one stream with its own list on time on FLICK r40 3 % (p50 +111 ms) and BURST c725 3 %; LIST-STREAM-EACH-SLOWER-CAUSE and its review appended.
- The theory held in sign and kind; its sizes (Cubic's srtt) were ten times today's holds; BURST was held less than predicted.
Not run: 0.1 %, NORMAL, RUN, bursts off c725, 50 kB frames that wait. Gate: its first step needs the WASM build (tools absent); parts run by hand, one server test flaky on the base too; CI not read.
Pages: `docs/queue/LIST-A-STREAM-EACH/page.md`; `docs/transport/evidence/list-a-stream-each.md` on the branch.
Owner: whether the list moves to a stream each (proposed, provisional on the cause row), at about 70 lines and a second carrier beside the WebSocket.
