state: done
started: 2026-12-25 17:25 UTC
heartbeat: 2026-12-25 17:39 UTC
by: j6S56jGx
outputs: claude/server-write-ahead e8c5036e5, PR 904

## Plan

Decided here: the design of the server's write-ahead (what it begins, in what rank, what it discards), theory only.
Options, simplest first: (d) today's rank, a depth in the page; (a) a bound on unsent bytes, no re-rank; (b) re-rank,
newest want first, begun frames paused; (c) both. Each is read against quinn-proto 0.11.19 / quinn 0.11.11 as patched
(the scheduler, `set_priority`, `reset`, the 10 MB send window), the server loop (`server.rs` `steps`, `link.rs`) and the
page (`downloader.js` `serveWant`). Ruled out by: a cell worse than what ships with no gain elsewhere; memory past the
window; a frame cut against the owner's rule. Checked by: the jump drawn in time per design, a derived table on the
links of `link-conditions.md`, an advocate against the idea from a session given none of the text, then the review.
Output: `docs/transport/evidence/write-ahead.md`, one line of `docs/transport/design.md` §Open, LIST-BOUNDED's §5
amended in `docs/design/evidence/list-with-a-bound.md`, the transport line doc; draft PR into `claude/list-bounded`.

## Resume

2026-12-25 17:38 UTC: 18:35: page, trial amendment, design.md Open item, line doc pushed (claude/server-write-ahead). Next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/SERVER-WRITE-AHEAD-MODEL/gate.log, then draft PR into claude/list-bounded, then ledger.py done.
2026-12-25 17:37 UTC: 18:20: docs/transport/evidence/write-ahead.md pushed (4d3f65106). Next: amend list-with-a-bound.md §5 (arms R, LR; B's prediction), design.md §Open line, transport line doc within 12 288 B, gate, draft PR into claude/list-bounded.
2026-12-25 17:34 UTC: 17:55: branch claude/server-write-ahead from claude/list-bounded; lab/write-ahead/table.py pushed; advocate (do nothing) returned, its text goes into the page's §8. Next: docs/transport/evidence/write-ahead.md, then list-with-a-bound.md §5 amendment, design.md §Open line, transport line doc, gate, draft PR into claude/list-bounded.
2026-12-25 17:25 UTC: claimed. Next: the brief.

## Result

Theory only (nothing built or timed): docs/transport/evidence/write-ahead.md on claude/server-write-ahead e8c5036e5, draft PR 904 into claude/list-bounded.
Read in quinn as patched: quinn sends the highest-ranked stream first, packet by packet. A reset gives back a stream's unsent bytes. set_priority does not move a stream already queued (a raise only takes effect once the stream is next sent).
Today's 3.5 s jump at r150 is our own rank (earlier asks first) behind three owed frames. The page holds back its new ask, but that wait is hidden behind the rank. Neither the buffer nor the loop adds anything at depth 4.
A bound alone (or under today's asks) changes nothing at a jump: list-with-a-bound.md §4 is corrected in place.
Design (c) (rank by want, newest first; begin while the newest want's unsent bytes < cwnd; let go frames with no byte sent; reset the oldest paused frame only when memory runs short) is nowhere worse than what ships on 8 links × 3 sizes. With four asks owed it is 1.5–4.3 × faster on 2.15 MB frames (derived). It needs two page changes: send the new head at once, and treat a reset as not landed.
The bounded list without pausing loses to what ships in 5 cells (large frames, deep queues).
WebSocket: no rank is possible, so only TCP_NOTSENT_LOWAT near cwnd works, and not behind a proxy's buffer. Under nearby all of this acts only during the opening fill. How often readers jump then is not known.
The bounded list's trial is amended before its first counted run: arms R and LR, with predictions and refutations. The advocate against any change has its text kept in §8.
Fixtures: arithmetic on others' link medians, one jump with the frame ahead half sent, no loss.
Gate: it stops at its prerequisites here (the WASM build is missing). The comment budget and the line-doc size pass. check_links shows 4 unresolved links, all in files this branch does not touch. CI did not run.
No fix row was added: the bounded list's trial is this finding's action, amended.
Owner decision: may a begun frame pause (design (c))? If not, the bounded list is the design.
