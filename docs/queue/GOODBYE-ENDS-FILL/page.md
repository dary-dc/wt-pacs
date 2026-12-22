# GOODBYE-ENDS-FILL: does a reader's goodbye end a fill at its next frame?

Written 2026-12-22 by the GOODBYE-ENDS-FILL session, pushed before the first counted row. The change under test:
`claude/goodbye-ends-fill` `1f2d8e828` over `claude/release-v0` `822bfd511` (the parent): `forward`
(`server/src/transport/server.rs`) turns the peer's goodbye (`Ok(None)`: a FIN on the QUIC control stream between
messages, or a WebSocket Close) into `Command::EndSession`, which the planner takes between a fill's frames.

## The decision

Whether the change goes to review as the fix of the stop waste `docs/queue/WASTE-DISK/page.md` §Result counted
(a fill read on after the WebSocket reader's Close: 1–66 frames, up to 10.8 MB, in its stop cells).

| outcome | leads to |
| --- | --- |
| A. fix: frames read after the close ≤ 1 in every row; parent > 1 in some | the change goes to review as the waste's fix on both carriers |
| B. both arms alike (medians within 1 frame), each > 1 in some rows | the frames read after the client's close are not the fill running on after the server read the Close; the change goes to review for the QUIC FIN (its wire test) and the WebSocket count gets its own explanation and, if a waste, a fix row |
| C. fix ≤ 1 nowhere better than the parent and the parent ≤ 1 too | the 1–66 of WASTE-DISK did not recur; said so, the change kept for QUIC only |

## Predictions

* **P1 (the brief's, derived from WASTE-DISK's reading of the code):** on the fix, `frames_read_after_close` ≤ 1 in
  every row. Refuted by any fix row above 1.
* **P2 (theory, this session, from the source):** the parent stops at its next write too once the server has read
  the Close: tungstenite 0.28 `protocol/mod.rs` refuses a write after it: "// Do not write after sending a close frame.
  if !self.state.is_active() { return Err(Error::Protocol(ProtocolError::SendAfterClosing)); }" (the state leaves
  `Active` when a peer's Close is read), and a failed write ends `steps`. So on the WebSocket the two arms differ by at
  most about one frame (the parent reads the frame it then cannot write), and any count above that in both arms is
  the time between the client's `close()` and the server's reading the Close. Refuted if the parent's median exceeds
  the fix's by more than 2 frames in a cell.
* The wire test `a_fin_mid_fill_ends_the_fill_at_its_next_frame` (QUIC FIN) gave 200 of 200 frames on the reverted
  line and ≤ 101 on the fix (2 of 2 each, before this page): the QUIC FIN path ran on; that is a test, not a count.

## Protocol

`lab/waste-disk/count.mjs` as written (`claude/waste-disk` `b11678b9c`: the product's downloader over the WebSocket,
`strace` of the server, 0.4 s after the close), `--only <fixture>/<cache>/stop --rounds 1`, one session a run, its own
server. Arms: release builds of `series-server` and `pack-series` with `--features series-server/lab-levers` at the
parent and at the fix, in two target dirs. Units arm × fixture (s164k, s2500k) × cache (warm, miss), 8 a round, in
`lab/order.mjs` order (`order(UNITS, round)`), 6 rounds: 48 rows. Driver: `run.mjs` beside this page; rows
`rows.jsonl` here, each with `arm`, `campaign_round`, `campaign_prev`. A failed run is reported, not rerun silently. One
uncounted pilot round first checks the mechanics; its rows are `pilot.jsonl` and no claim uses them.

## Fixtures and limits, named before the run

Synthetic series (WASTE-DISK's s164k: 200 × 164 000 B; s2500k: 24 × 2 500 000 B), one 4-vCPU cloud container, loopback,
one session at a time, far below saturation (not measured). Counts, not time. The WebSocket only: the QUIC path's
behaviour on a browser's `close()` is not reached by a browser harness here; on QUIC a browser `close()` reaches the
reader as an error (`Command::Failed`) on both arms, and the FIN case is the wire test above (theory for browsers).
