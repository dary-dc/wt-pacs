state: done
started: 2026-12-24 02:20 UTC
heartbeat: 2026-12-24 02:32 UTC
by: ira89253
outputs: claude/ideal-protocol, e15fb2378, PR 763

## Resume

2026-12-24 02:31 UTC: page at e15fb2378; gate log pushed (WASM prerequisite stop, docs steps by hand pass); next: PR 763 body, done
2026-12-24 02:30 UTC: page amended at 3de10a6a3 on claude/ideal-protocol (§0, §7-§10, summary, gesture table, plain words); next: re-read the page, line doc, link check, PR 763 body
2026-12-24 02:26 UTC: code read at release-v0 8d8f81d40 (fod, planner, server.rs, frame-session.ts, downloader.js); finding: today's server keeps no memory, both measured twice-sent causes are the client's; recommending no memory + an answered end_stream; next: amend docs/design/protocol.md on claude/ideal-protocol
2026-12-24 02:20 UTC: taken; reading the code for every message at claude/ideal-protocol e4cbc572e; next: amend docs/design/protocol.md in place
2026-12-24 02:20 UTC: claimed. Next: the brief.

## Result

Done: `docs/design/protocol.md` amended in place on `claude/ideal-protocol` `e15fb2378`, draft PR 763 (into `claude/release-v0`) updated; docs only, nothing built or run.
(1) §0: every message today and proposed, both directions, read at `claude/release-v0` `8d8f81d40`: who sends it, when, its bytes, what answers it; the closes and their codes; the exact (lossless) ask included.
(2) §7, read: today's server keeps no memory (`planner.rs`), so a frame asked again is already sent again; both measured duplicates are the client naming a frame on its way: a jump during a list 1.24-1.29x sent for each byte needed, the opening 1.050x; their fixes, `fill_ended` (PR 667) and PR 774, measured 1.00x and 1.002x. Memory that skips adds five ways to lose a frame (decoder lost, cache let go, a stopped stream, a late copy dropped, an old page) and saves nothing the client does not already track. Recommended: no memory, a bit a frame for the report only.
C, the want on the wire, withdrawn (corrected in place, §2-§6 kept as the record): it needs that memory; without it a replacing want sends twice or loses (theory).
(3) §8: a jump stays the same messages; its own message would save at most 3 held asks (1.05x at a 65-frame window, 1.00x on dbts_a1, derived). (4) §9: the counts the server and the page add, and what each answers. (5) §10: with one downloader the exact ask is `request_frame` for frame N + i (PR 771).
Fixtures and limits: all read or derived from others' runs (dbts_b1 on a relay and an LTE stand-in, GitHub runners, headless Chromium); line counts estimated by reading; no phone, no timing.
Gate: `--quick` stops at the WASM prerequisite here; line-doc size (12 286 B after the scratch merge's conflict in `docs/lines/transport.md`) and links pass by hand: `docs/queue/MESSAGES-COMPLETE/gate.log`.
For the coordinator: WANT-MESSAGE-TRIAL builds C, which this page now withdraws; whether it still earns its row is yours.
In plain words: the server already sends whatever it is asked, every time, so it cannot lose an image; the waste found came from the browser asking again for images already on their way, and both causes have measured fixes. The proposal keeps today's messages, adds one short message from the server saying where it stopped a batch, drops one nobody sends, and counts repeats instead of hiding them.
Owner: yes or no to no memory on the server and `fill_ended` as the messages the team is shown; and whether C's trial still runs.
