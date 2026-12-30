state: done
started: 2026-12-30 21:52 UTC
heartbeat: 2026-12-30 21:59 UTC
by: DuC5MVGi
outputs: ledger docs/queue/LIST-MESSAGES-UNDER-OVERLOAD-REVIEW/findings.md at e2348f5b81; fix rows appended; no branch, no PR

## Plan

Blind review (§Reviews of queue-measure-2026-12-22.md) of `docs/queue/LIST-MESSAGES-UNDER-OVERLOAD/page.md` at e5194dfa1c.
(1) Reads: `sendList` in downloader.js and `Planner::decide`/`asks_ahead`/`push` in planner.rs on claude/ordered-list at 36a13101a6;
today's ask (37 B, four in flight) on claude/release-v0; the channel capacity in server.rs.
(2) Counts: rerun up.py on the kept rows of claude/list-losses-traced; compare with messages.txt and §2's table.
(3) Probe: apply probe.diff at 36a13101a6, rerun `twenty_lists_waiting` and the lib tests; mutate the fix (lists counted again;
no drop of a list in hand) and check the probe catches each.
(4) Derived numbers recomputed (0.84 s, 17 MB/s, 3.6 kB/s, 65 000 lists/s); labels read; claims kept inside the fixtures;
§4's ways looked at for one below its best.
Ends "holds", or fix rows (a fix and its review appended to queue-list-2026-12-30.md, and to ORDERED-LIST-LIMITS-BUILD's needs).

## Resume

2026-12-30 21:53 UTC: 2026-12-30 21:53 UTC: plan pushed; reads of planner.rs/server.rs done (server.rs:296 channel capacity ASKS_AHEAD bounds what decide can poll: the fix may not reach the newest list). Next: apply probe.diff at 36a13101a6 in /tmp/rv, rerun, then a channel-level probe in server.rs tests.
2026-12-30 21:52 UTC: claimed. Next: the brief.

## Result

Done 2026-12-30: fix rows. Blind review of `docs/queue/LIST-MESSAGES-UNDER-OVERLOAD/page.md` at e5194dfa1c against `claude/ordered-list` at 36a13101a6. Findings: `docs/queue/LIST-MESSAGES-UNDER-OVERLOAD-REVIEW/findings.md`, with `channel-probe.diff`.
Holds (recomputed): `up.py` rerun on the kept rows of `claude/list-losses-traced` gives `messages.txt` line for line. Every derived number recomputes (0.84 s, about 17 MB/s, 3.6 kB/s, 52 kB/s of ACKs, 0.07–0.13 core). The reads of `sendList`, `decide` and `steps` are right. The page's probe gives 35, 75, 95, and 95 with its fix; 224 lib tests pass (its 222 plus 2 review probes). No cap on the page is right.
B1 (blocker, measured): the fix is shown with a `poll` that holds all twenty lists. In the server, messages come through `mpsc::channel(ASKS_AHEAD)` (`server.rs:296`), whose reader task blocks once eight are waiting. Through the real `drive` loop and that channel, one slow 300 ms serve, twenty lists sent: the first write is frame 35 (list 7) with the fix as without it, in every run on both runtimes. Fixture: a recorder pipeline, no QUIC, no disk.
m1: "one message per step" does not match the rows (a flick is one step and 20 lists). m2: SMALL r40 "493–544" mixes the T and B arms. m3: the page's probe asserts nothing.
Appended: LIST-MESSAGES-UNDER-OVERLOAD-FIX and its review. ORDERED-LIST-LIMITS-BUILD now also needs LIST-MESSAGES-UNDER-OVERLOAD-FIX-REVIEW done.
No branch or PR, nothing merged. The line doc is unchanged, because this queue's rows have no entry in `docs/lines/coordination.md`.
For the owner, in plain words: the page's answer to your question holds. Sending a list at every gesture costs the server almost nothing, so the page needs no cap. The page also found a real flaw in the server: it can act on an old list when many arrive while it is busy. But its four-line repair does not work in the real server, because the server only takes eight messages off the connection at a time and the rest wait unread. I checked this in the server's own loop, and it still sent the wrong frame first. The fix row has to get the newest list past that queue of eight, for example by keeping only the newest list in a slot of its own, and then correct the page.
