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

## Result (2026-12-22, counted after this page's push at `1f945b65f`)

Rows `rows.jsonl` (48: 6 rounds × 8 units, `lab/order.mjs` order, none failed or rerun); pilot `pilot.jsonl` (8, uncounted).
Built: parent `822bfd511`, fix `1f2d8e828` (the binaries differ). Fixtures and host as named above.

`frames_read_after_close`, rounds 0–5, and its median (measured):

| cell | parent | fix |
| --- | --- | --- |
| s164k warm | 46, 0, 4, 4, 3, 35 (4) | 0, 6, 30, 14, 27, 61 (20.5) |
| s164k miss | 4, 26, 26, 21, 52, 26 (26) | 8, 0, 24, 49, 13, 36 (18.5) |
| s2500k warm | 1, 4, 2, 0, 4, 4 (3) | 4, 3, 4, 4, 4, 0 (4) |
| s2500k miss | 4, 2, 4, 3, 0, 0 (2.5) | 3, 0, 2, 0, 0, 0 (0) |

* **P1 refuted**: the fix read up to 61 frames after the client's `close()`; above 1 in 16 of 24 rows.
* **P2 holds**: no cell's parent median exceeds the fix's by more than 2 frames (the widest gap is the fix's own,
  s164k warm). **Outcome B.** The spread within an arm (0 to 61) is far wider than any difference between arms.
* Frame bytes read ÷ sent: parent 1.36–2.31, fix 1.39–2.53 (s164k); 1.50–2.17 both (s2500k). Frames sent are the same
  in both arms (50–56 / 6): the reader sees nothing different.

*An added check, not pre-registered:* one fix session (s164k warm) traced with its files kept and the client's
`close()` time printed (`count.mjs` copied with one `console.error`): 38 frames read after the close. The server read a
frame every 0.4–0.7 ms from before the `close()` until it closed the socket 19 ms after it: the fill ran at the link's
pace for 19 ms after the client's `close()`, then stopped at once. So on the WebSocket the frames read after the close
are frames read **before the server read the Close**, which neither arm changes; once read, the Close ends the fill at
the next write on the parent (tungstenite, P2) and at the next frame on the fix. Where the 19 ms go (the client's send
of the Close, or the server's reader waiting for the split stream's lock while the writer never pauses) is not
established here: theory only. Row WEBSOCKET-CLOSE-LAG and its review are appended to find it and fix it.

**Verdict, in its scope** (synthetic series, one container, loopback, one session at a time, WebSocket): the change does
not reduce the stop waste WASTE-DISK counted; that page's reading of its cause was wrong for the WebSocket. The change
does what the wire contract says for a FIN on QUIC's control stream (the test: 200 of 200 frames sent after the FIN on
the reverted line, ≤ 101 on the fix), which no product client sends mid-fill today (every client closes the whole
session: `ws-session.ts` `socket.close(1000)`, `session.ts` `transport.close()`, `client/native` `connection.close`).
It goes to review as a correction of the server to its contract, not as a measured saving.

## In plain words

When a reader leaves halfway through loading a series over the WebSocket, the server goes on reading frames from disk
and sending them for a short while. An earlier count blamed one line in the server that ignored the reader's goodbye.
That line is now fixed, and on QUIC the fix matters (a test shows the fill stopping instead of running to the end),
but on the WebSocket it changes nothing: counted 6 times in each of 4 cells, both versions read about the same
number of extra frames, anywhere from 0 to 61. A traced session shows why: the server stops as soon as it reads the
goodbye, but it reads the goodbye about 19 ms after the reader sent it, and at local-link speed that is up to 38
frames. Finding where those 19 ms go is queued as its own row. Everything here is counted, not timed, on synthetic
series in one cloud container with one reader at a time.
