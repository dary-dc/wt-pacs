state: done
started: 2026-12-23 16:33 UTC
heartbeat: 2026-12-23 16:45 UTC
by: fS2JEv4r
outputs: claude/ideal-protocol, 23c194d09, PR 763

## Resume

2026-12-23 16:43 UTC: advocates folded in, C recommended, pushed 4d375710d; next: line doc transport.md (size limit), draft PR into claude/release-v0, done
2026-12-23 16:38 UTC: protocol.md draft pushed 68f929564; next: three advocate subagents (A today, B window, C ranges) write their cases, fold into §Advocates, line doc docs/lines/transport.md, PR draft into claude/release-v0
2026-12-23 16:36 UTC: sources read (WIRE.md, both ADRs, downloader.js, controller.js wantOrder, planner.rs; RFC 9218/9110, moq-transport-23, PS3.18 2026e); next: write docs/design/protocol.md, push, then 3 advocate subagents (today, window, ranges)
2026-12-23 16:34 UTC: branch claude/ideal-protocol from release-v0 f893d7743 pushed, nothing written yet; next: read WIRE.md, the two ADRs, the scroll API, downloader; write docs/design/protocol.md
2026-12-23 16:33 UTC: claimed. Next: the brief.

## Result

Done: `docs/design/protocol.md` on `claude/ideal-protocol` (`23c194d09`), draft PR #763 into `claude/release-v0`; docs only, nothing built, nothing run.
Candidates: today's messages (A); the client's want on the wire as ranges, replacing the last (C); one `window` message, the server computing the order (B). `request_frame` stays in C and B, for one frame now.
Recommended for the team: C. It is one message a gesture, where today sends one `request_frame` a missing frame, up to 65 after a jump (read). It sends no frame twice in a session; today a jump that lands on a frame a run has in flight sends it again, 1 + f/F, about 1.018 x for `dbts_a1` (derived, frequency not measured). It is about -130 lines in the downloader, and roughly -90/+50 on the server (read, not built). It keeps the order on the client, as `reject-server-ordering.md` asks. B carries less than the order needs (held groups, decode state, levels), so that ADR still rules against it unless one order is shared by both clients. `reject-server-cancel.md` stands for a new reason: a frame in flight is kept by the cache.
Nothing is shown faster: the one comparable run (row 249, 2026-10-16) tied or lost alone. What would refute each is in the page's §6.
Advocates for A, C and B (fresh subagents of this session that wrote none of the page) corrected the first draft, which had B first. Their corrections are taken, their cases kept.
Sources quoted verbatim: RFC 9110, RFC 9218, draft-ietf-moq-transport-23, PS3.18 2026e (fetched 2026-12-23). Fixtures: `dbts_a1`'s size only; no run.
Gate: not runnable here (`client/transport/wasm/pkg` missing, a prerequisite; the log is in `docs/queue/IDEAL-PROTOCOL/gate.log`). The branch has no CI trigger. Line docs are within 12 288 B on a scratch merge onto `claude/release-v0`.
No fix row: the waste found (a frame sent twice) is what the proposal is for, and building it now would pre-empt the team's choice. IDEAL-PROTOCOL-REVIEW is next.
For the owner: today the browser asks frame by frame, and a jump costs one message per missing frame and can repeat a frame. The proposal is that the browser send its whole wanted list in one message, and the server remember what it sent. It is simpler, with fewer messages and no repeats, but not shown faster. Owner's decision: C (the browser keeps the order) or B (one order shared by browser and native app, built once).
