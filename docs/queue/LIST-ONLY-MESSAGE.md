state: done
started: 2026-12-30 21:39 UTC
heartbeat: 2026-12-30 21:46 UTC
by: 6ejodu9H
outputs: ledger docs/queue/LIST-ONLY-MESSAGE/page.md at a0ee8ac1b2; nothing built

## Resume

2026-12-30 21:45 UTC: page pushed (docs/queue/LIST-ONLY-MESSAGE/page.md); next: ledger.py done with the result
2026-12-30 21:41 UTC: reading claude/ordered-list 36a13101a6 (downloader.js, frame-session.ts, planner.rs, link.rs, WIRE.md); nothing pushed; next: write docs/queue/LIST-ONLY-MESSAGE/page.md in /tmp/wt-ledger and push
2026-12-30 21:39 UTC: claimed. Next: the brief.

## Result

The list can be the only message that asks for frames (read on `claude/ordered-list` 36a13101a6, theory; nothing built or run): `docs/queue/LIST-ONLY-MESSAGE/page.md`.
Cases (read): a failed decode is withheld by the store and never asked again, so it needs nothing (corrects ORDERED-LIST-LEANER §1 row 1); what needs a way is a frame the page let go or whose kept copy went bad (no store or a full one is the common row: private windows, a `nonPersistent` web view) and the exact frame.
Not asking again is not neutral (read): a listed frame the server's bit skips is owed, so after the 3 s stall the page re-dials and, with no network change, moves to the WebSocket.
Ways weighed: `request_frame` stays; bits cleared on acknowledgement (frames twice, model, cited); the list says it; the page keeps bytes (decoder rows only); a new connection (resends what was on its way); the exact frame on its own connection (the design one connection replaced).
Proposal: `want {order, forget}` alone. `forget` names once a frame received in this connection and needed again; the server clears its bit, then takes the order. The exact frame is entry n+i, ranked in the exact band by its index. `request_frame`, `stream_frames`, `end_stream` go; the opening ask reads as a one-range list. About −370 product lines, estimated by function, not counted.
Gives up: a per-frame refusal, the 15 s per-ask timeout, the read-ahead of named asks and the exact write out of the loop (the press without the shallow buffer is unmeasured), the lab harnesses and the WASM client until they speak `want`, and the keep part unless WIDER-AND-WHOLE-WORTH puts it in the list.
No fix row: nothing here is a defect the reader pays for in the build (the never-written path is reached only on a server framing bug); the LEANER correction is stated on this page for its review to check.
No output branch, so no line doc was updated; docs/lines/transport.md on `claude/ordered-list` is another row's.
Fixtures: code at one commit; sizes from the model's 20 to 200 kB frames and the 1.64 MB figure LEANER cites; no browser, no link, no time.
The owner's decision: take C′ (the list alone, with `forget`) to a build row, or keep `request_frame` beside the list.
