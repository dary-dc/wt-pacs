state: done
started: 2026-12-10 17:58 UTC
heartbeat: 2026-12-10 18:02 UTC
by: rn9LDM7G
outputs: findings here; docs/queue/MESSAGES-REVIEW-REVIEW/jump.mjs and jump-out.txt (the probe of B1); fix rows MESSAGES-REVIEW-FIX and MESSAGES-REVIEW-FIX-REVIEW appended to docs/queue-client-2026-12-09.md; nothing pushed to claude/messages-review, nothing merged
## Resume
2026-12-10 18:04 UTC: claimed (queue-client-2026-12-09.md; queue-2026-12-09.md: HOST-OUTAGE and RANKED-DEEP-CAUSE running, H3-/TCP- rows not before 18:30; MODES-ONE-WINDOW-FIX-REVIEW's input finished 17:57, under 20 minutes).
2026-12-10 18:02 UTC: done. Read blind: every message set listed from the code first (view.js, view-worker.js, consumer.js, downloader.js command and toConsumer, decoder.js, paint-worker.js, painter.js, the TS session, server.rs forward), then §9 of claude/messages-review ffe73644c against it. Release tip 95c78e0e9 unchanged since the row read it. Nothing to resume; next: MESSAGES-REVIEW-FIX.
## Result

**Read at** `claude/messages-review` `ffe73644c` (`docs/design/api-v0.md` §9) against the code at `95c78e0e9`, by a session that wrote none
of it. **Fixtures and limits**: a reading of one commit; one probe of the downloader (B1) in Node with a fake transport
(`decode: false`, no decoders, 40 frames, G 1, `askDepth` 4, frames 0-2 held, a jump to 20 during the run 0-39), so the
order of wire messages is **measured** there and nothing about timing; no gate on any deletion; `check_links.py` 0 unresolved and
`check_personal_paths.sh` clean on `ffe73644c`; the rest of the gate not run (docs only).

**Every message listed: yes.** My own count before reading §9 matched it: page and `View` 9 intents (`tick` without caller), 10
calls (`connect`, `connectExact`, `metrics`, `strip` the product's; `repaint`, `ledger`, `cine`, `check`, `close` lab; `valueAt`
its test), 6 events; downloader 10 in (`link` on the worker, then `start`, `dial`, `ask`, `want`, `check`, `metrics`, `ack`,
`undelivered`, `close`), 11 out; decoder 2 in, 4 out, and `frame` on the pixel port; the paint worker's 2 in, 3 out; the wire's
four client messages, `frame_error` and `?ask=`. Not listed, rightly: the settle checks' workers (`client/paint/settle-*`, checks
only) and `clock.js`'s self-posted `MessageChannel` (a timer). `end_stream`'s and `end_session`'s senders re-searched across
`client/`, `lab/`, `server/`, `common/`: as §9 says. M7 holds: `refused` is called only by `onError`, which only `#failOne` calls,
with an index ≥ 0.

**B1 (blocker): §9.2's jump diagram is not what the code sends.** It draws `request_frame{i}, … up to askDepth` and then
"on the last ask's envelope head: `stream_frames{rest}`". In `downloader.js` `serveWant` (lines 447-469) the jump moves
`wanted` into `ended` and clears it, so `ask()`'s release on the head (line 480) calls `issueFill` with no run to issue; and
`unsent` excludes every frame still recorded by the ended run, so only the head is asked. The rest goes out when the head
**lands** (`landed` → `forgetEnded`, line 300, then `serveWant`): one `stream_frames` only when the want ascends `askDepth` frames
or more from there (keep-ahead's order toward +1), otherwise as asks, `askDepth` owed at a time, one more per landing, with no run
at all. **Measured** by the probe (`MESSAGES-REVIEW-REVIEW/jump-out.txt`): ascending want: `ask 20 | head 20 | land 20 | run 21-39`;
fill mode's alternating order (`wantFrom`, G 1): `ask 20`, then 37 more asks, never a run. `docs/ARCHITECTURE.md` §A jump has it
right ("the remainder as a new run (or asks), once no ask is owed"). It is a blocker because M9 (the one behaviour §9 calls the
bigger question) is weighed against this rebuild.

**B2 (blocker): M5's cost names too few readers.** §9.1 and M5 say only `Controller.ledger` and two `lab/av1/delivery` pages read
`stats()`. Also: `lab/session-survival/page.js:48` (`resumedAt` and `recycledAt`, the survival lab, the one reader of `recycled`'s
times), `lab/viewer/check-view.js:97` (`stats().exact`, the viewer check), `lab/viewer/levers.js:66` (through the ledger),
`lab/harness/index.html:77` (`inFlight`), `lab/downloader-cost/page.js:95` (the whole `stats()` into its rig, `reads.mjs:121`). And
"the downloader keeps … the route counts" is a move, not a keep: today the consumer counts each frame's `route` and `exact` as it
arrives, decoded frames on the pixel ports, which never cross the downloader (it would count from the decoders' `done`).

**Minors.** m1: the open diagram draws `pixel-port ×D` on `dial`'s line; `spawn` posts it at `start` (line 762), before the dial;
and `renderer` against `connect`'s reply has no fixed order (a `setTimeout` against the port's queued `started`). m2: the close
diagram draws `closed` before the reply; `CALLS.close` returns at once, so the reply is posted first. m3: M5 and M6 "cost none":
`metrics()` on a closed client answers the consumer's own `cached` counts (`#ended`), which the visit report reads; moved into the
downloader they would read zero once it has closed. m4: M3's deletion list leaves out the `endStream` stubs of the fakes
(`client/contract/fake-transport.ts`, `worker-fake.ts`, `client/view/window.test.mjs`, `lab/proposals/r3_arm.test.mjs`,
`downloader.test.mjs`). m5: §9.1 lists `?ask=frame:N` beside `fill:A-B`; the server takes both, but no client sends `frame:N`
(`openingAskUrl` builds `fill:` only).

**For the owner, in plain words**: the page that lists every message between the parts of the viewer is complete: I counted the
messages myself before reading it and found the same ones, and its claims about who sends what hold. Two things on it are wrong
and need fixing before you decide from it. First, its drawing of a jump: after you jump, the downloader asks the server for the
frame you jumped to, and only once that frame has arrived does it ask for the rest, as one continuous download if the rest runs
upward from there, and otherwise frame by frame, four at a time; the page drew the rest as starting earlier and as one download.
That matters because the page's biggest question (whether the server should keep one ordered queue) is about exactly this
rebuild. Second, one proposed deletion (folding three lab-only replies into the metrics answer) is cheap but touches more lab
tools than the page says, among them the viewer check and the survival lab. Neither changes the list of candidates; a short fix
row corrects both in place.
