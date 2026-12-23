# IDEAL-PROTOCOL-REVIEW: findings

Blind review (2026-12-23) of `docs/design/protocol.md` on `claude/ideal-protocol` at `23c194d09` (PR 763), docs only,
code read at its base `claude/release-v0` `f893d7743`. Nothing built or run for the page; this review ran only the
docs checks below. One blocker, one major, five minors, one nit.

## B1 · The cancel refusal is said to stand under C and B, which reverse it

§4 *The two refusals*: "**The refusal stands, for a new reason**, under every candidate". But under C and B a new
`want`/`window` replaces the last, and the server walks the new order (§2 C: "The server walks the order"; §4's row
*frames on their way*: "the server re-orders only what it has not written to the transport"). A frame of the old order
the server has not yet written and the new order does not hold is never sent: the server drops work it still holds.
That is what `docs/adr/reject-server-cancel.md` refused (the page's own reading: "does dropping asks the server still
holds bring the wanted frame sooner?"), and `reject-server-ordering.md` §3 says of a jump: "A jump changes whether the
backlog is wasted or reused, not how long it takes to drain". Under A the server serves the ≤ `ASKS_AHEAD` (8) asks in
hand whatever the client wants next (`planner.rs` `next`, read). So A keeps the refusal and C and B reverse it, for
frames not yet written; the page tells the team the opposite, on a question the brief asked to be judged again.
The same section answers "Last-ask-wins is the wrong rule" with "no candidate uses ask recency", but the ADR already
covers the replacement C and B use: "Keying on window *generation* instead of ask recency fixes that inversion. It does
not save the idea." (§2).
*Fix:* say that C and B supersede the cancel refusal for frames not yet written, and judge that on today's goal (bytes
sent for each byte needed, the owner's 12-23 rule) as well as on the ADRs' latency bound, with its limit (only what is
not yet written, behind up to 6 MiB of credit); answer the generation sentence; carry the change to the one-screen table
(a row: what happens to asks the server holds) and the owner's paragraph.

## M1 · The code count leaves out files that change

§5 counts the downloader, `frame-session.ts`, `ws-session.ts`, `planner.rs`, `common/fod`, "`planner.rs`'s run tests
(about 8)" and the downloader's tests. `git grep -l "fillFrames\|stream_frames"` at `f893d7743` also names, under
C and B alike: `client/transport/wasm/src/session.rs` and `lib.rs` (the WASM client's fill and `end_stream`);
`client/contract/clauses.ts` (the `cancellable` clause checks "end_stream was sent"), `dispatch-rig.ts`,
`downloader-rig.ts`, `ring.ts`, `ask-during-fill.html`; `client/transport/ts/test/run.ts`; `server/src/transport/server.rs`'s
wire tests (`stream_frames_range_arrives_whole_and_alone`, `empty_stream_frames_is_the_whole_series`,
`end_stream_stops_a_fill_on_the_wire`) and `pipeline.rs`; `client/telemetry/` (`parse.ts`, `report.ts`,
`session-telemetry.ts`, `wrap-session.ts`, `test/run.ts`). *Fix:* count them, or list them as changing and uncounted.

## Minors

* **m1** B's "74 with `have` `[[0,55]]`" (§4): the message as §2 writes it, `{"op":"window","at":100,"dir":-1,"count":65,"have":[[0,55]]}`,
  is 60 B + the 4 B length = 64 B (65 at a four-digit `at`). C's own example in §2 is 111 B with its `have`, outside
  "74–102 B": say the range is without `have`.
* **m2** "37 lab files speak `request_frame` or `stream_frames`": `git grep -l "request_frame\|stream_frames" -- lab`
  at `f893d7743` gives 23; with `requestFrame`, `fillFrames`, `end_stream`, `endStream`, 59. Give the command.
* **m3** "queue row 249" in `docs/` (§1, §2 D, §6): `CLAUDE.md` §Docs keeps queue-row names in the ledger; name the
  measurement by its evidence file, as the page already links it.
* **m4** §Advocates: "Each from a session that wrote none of this page"; the row's status file says "fresh subagents
  of this session". Say which.
* **m5** For a step or a steady scroll, A and C both send one message, C's at 74–102 B against A's 38 B; "one message a
  gesture" gains on a jump and a turn only. The summary and the owner's paragraph should say so.
* **n1** The MoQ sentence "When a subscriber narrows their subscription …" is §9.5.1, not §9.5.

## Checked and right

* Every RFC 9110 (§14.2, §15.3.7.2), RFC 9218 (§4.1, §7) and draft-ietf-moq-transport-23 (§9.11, §9.5, §5.1; dated 2 November
  2026) quote is verbatim, fetched 2026-12-23; both PS3.18 quotes verbatim in the current edition, which reads 2026e
  (the 2026e URL itself answered 404, so its section numbers were not checked).
* The code the page cites says what it says: `serveWant` (33 lines, "crosses twice"), `askDepth: 4`, `ASKS_AHEAD` 8,
  the ask ending a fill unless `fill_resumes`, `VIEW_MEMORY` 256 MiB and 65 frames of `dbts_a1` (56 × 1142×1785,
  `docs/FIXTURES.md`), `AHEAD_PER_BEHIND` 3, `wantOrder`'s rule and the §2 C example's prefix, the keep formula,
  `cache.js`'s full-cache drop, `store.want(this.want(), …)`, `api-v0.md`'s `endStream` sentence; the ADR quotes;
  `request_frame` 38 B and `stream_frames` 45 B with the 4 B length; the A/A spread ×0.980–1.008; 1 + 1/56 ≈ 1.018.
* The brief's five parts and the advocates are present; B's narrowing to `at`, `dir`, `count` is argued.
* On a scratch merge onto `claude/release-v0` (`f893d7743`, merge `01143ad62`): `scripts/check_links.py` 3 unresolved,
  the same 3 as the base; every line doc within 12 288 B (`transport.md` 12 258 B). `scripts/gate.sh --quick --no-browser`
  stops at its prerequisite `client/transport/wasm/pkg` (`gate.log`), as the row's own run did.
