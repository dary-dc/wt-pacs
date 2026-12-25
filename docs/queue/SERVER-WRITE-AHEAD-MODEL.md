state: started
started: 2026-12-25 17:25 UTC
heartbeat: 2026-12-25 17:38 UTC
by: j6S56jGx
outputs: claude/server-write-ahead e8c5036e5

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
