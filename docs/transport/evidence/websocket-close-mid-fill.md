# When does the server read a WebSocket Close that lands mid-fill?

A reader that leaves while a fill runs over the WebSocket calls `close()` (`client/transport/ts/ws-session.ts`). On
2026-12-22 a count of the server's disk reads found it reading and sending 0–61 frames of 164 kB after that `close()`,
with or without a change that ends the fill on the goodbye, and one traced session showed the fill running at the link's
pace for 19 ms after it, then stopping at once. The frames are read and sent for nothing: the reader has gone.

## The decision

*Decides:* where the milliseconds between the client's `close()` and the fill's end go, and the fix.

* **(a) The client's Close leaves late** (its `close()` behind its own receive work): shown by the Close's write on the
  client's socket landing well after `close()`. Leads to a page and no server change.
* **(b) The server's reader is not run while the fill's writer runs:** the reader and the writer share the socket
  through `futures_util`'s split lock (`websocket.rs`, `socket.split()`), each on its own task. Shown by the Close
  written on time and the server's first read of it landing well after, its writes running meanwhile. Leads to a
  server fix: the writer gives the reader a turn between frames, behind a test that fails first.

## Traced (2026-12-22, by the session that wrote this page; diagnostic, not counted)

`lab/waste-disk/trace-close.mjs` is the stop cell of `lab/waste-disk/count.mjs` (`claude/waste-disk` `b11678b9c`) with
the server's socket calls added to its `strace` and the client's `close()` time printed; the client process (node, the
product's downloader and `ws-session.js`) ran under `strace -e trace=write,writev,sendto,sendmsg` of its main thread.
Server: `claude/release-v0` `55da266aa`, release, `--features series-server/lab-levers`. Seven sessions, s164k (200 ×
164 000 B), warm and miss alternating, one at a time, loopback, one 4-vCPU container. Timelines:
[`websocket-close-mid-fill/traced.txt`](websocket-close-mid-fill/traced.txt) (made by `timeline.py` beside it), rows
`traced-rows.jsonl`, the server's calls of session 2 around its close `session-2-server.trace`.

**Measured.**

* The client's Close (a 30-byte TLS record) was written on its socket 0.6–1.6 ms after `close()` in all 7. **(a) is
  ruled out** on this client.
* In 4 sessions the server read it 1.1–2.0 ms after `close()` and read at most 1 frame after it.
* In 3 (sessions 2, 4, 5: 26, 25, 20 frames read after the close) its first read of the socket came 10.1–13.1 ms after
  `close()`. Meanwhile one thread went on alternating frame reads and socket writes (76–101 writes), and an idle
  thread's `epoll_wait` returned one event about 0.2 ms after the Close's write. In session 2 the read came on the
  writer's own thread 0.2 ms after a write met a full socket (`EAGAIN`); in 5 the same, 0.2 ms after; in 4, on another
  thread, with the writer still writing. The fill stopped within one frame of that read in all three.

**Theory, from the source, not observed directly** (`strace` does not see tasks): the reader, woken by the socket,
meets the split lock held by the writer, waits on it, and is woken again by the writer's unlock into the slot of the
writer's thread that runs next once the running task yields, which no other thread takes (tokio's multi-thread
scheduler, its "LIFO slot"). The writer never waits on the socket while the kernel takes its bytes, so it yields only
when the socket is full or when tokio's budget of 128 socket operations a poll is spent.

## The fix and its test

`WsWriter::send_frame` yields to the runtime (`tokio::task::yield_now`) after each frame's flush: a task waiting behind
it runs before the next frame, and once the reader has read the Close, tungstenite refuses the next write (the 0.28
source: `// Do not write after sending a close frame.` … `SendAfterClosing`) and the session ends.

Test `a_websocket_close_mid_fill_is_read_within_a_frame` (`server.rs`): a fill of 120 frames (64–185 kB), the client's
Close after the fourth frame's head, counting frame heads that arrive after it; at most 2 pass. **Measured:**

* *First form, two worker threads* (commit `4aa9cfbce`): without the yield, 41 of 120 in each of 4 runs (**derived**:
  the budget of 128 socket writes at about three a frame); with it, 1–5 in 70 of 71 runs alone and 13 in one, but 42 in
  2 of 4 runs inside the whole suite (four cores shared by every test). *Corrected the same day:* this page first gave
  that form's bound as 20, for what the socket buffers hold; the client cannot tell buffered frames from late sends,
  and on a loaded host the idle worker that polls the socket may not run either, so that form tests the host as much as
  the change.
* *The test as kept, one thread* (`current_thread`, so the order is tokio's scheduler's alone): without the yield, 41 in
  5 of 5 runs (3 alone, 2 in the suite); with it, 1 in each of 13 runs it printed (8 alone, 5 in the suite) and
  within the bound in 10 more runs of the suite.

*Theory:* on one thread the yield sends the writer behind the I/O driver's poll, which wakes the reader first. On many
threads it lets the reader run only once the driver has woken it, which an idle worker does at once on an idle host
(the traces above) and later on a saturated one; the counts below are on an idle host.

## Protocol (pre-registered 2026-12-22, before the first counted run)

`lab/waste-disk/count.mjs` as written (`claude/waste-disk` `b11678b9c`), `--only <fixture>/<cache>/stop --rounds 1`, one
session a run, its own server, driven by `run.mjs` beside this page (the driver of that 2026-12-22 count, arms
renamed). Arms: the parent `55da266aa` and the fix `4260d5b27` (the yield),
release builds with `--features series-server/lab-levers`, in two target directories. Units arm × fixture (s164k,
s2500k: 24 × 2 500 000 B) × cache (warm, miss), 8 a round, in `lab/order.mjs` order, 6 rounds: 48 rows. A failed run is
reported, not rerun.

**Predictions.**

* **P1 (the brief's):** on the fix, the median of `frames_read_after_close` is ≤ 2 in every cell. Refuted by any cell
  above 2.
* **P2 (this page, from the trace):** on the parent, a cell of s164k has a median above 2, as on 2026-12-22's counts
  (4 and 26). Refuted if no parent cell exceeds 2; then the counts do not show the waste, and the test alone stands.
* **P3:** frames sent before the close (`frames_sent`) differ by no more than 2 between the arms' medians: the yield
  does not change what the reader gets.

| outcome | leads to |
| --- | --- |
| P1 and P2 hold | the yield goes to review as the WebSocket stop waste's fix |
| P1 refuted | the yield is not enough: what the remaining frames are is traced and a further fix row is appended |
| P2 refuted | the waste did not recur in these counts; the test carries the change |

**Fixtures and limits, named before the run.** Synthetic series, one 4-vCPU cloud container, loopback, one session at a
time; node's WebSocket (undici) as the client, not a browser; counts, not time. Saturation is not reached and not
measured.

## Result (2026-12-22, counted after this page's push at `9e7e65b52`)

Rows [`websocket-close-mid-fill/rows.jsonl`](websocket-close-mid-fill/rows.jsonl): 48, 6 rounds × 8 units in
`lab/order.mjs` order, none failed or rerun. Built: parent `55da266aa`, fix `4260d5b27` (the binaries differ). Fixtures
and host as named above.

`frames_read_after_close`, rounds 0–5, and its median (**measured**):

| cell | parent | fix |
| --- | --- | --- |
| s164k warm | 13, 31, 3, 6, 37, 8 (10.5) | 4, 3, 3, 4, 2, 3 (3) |
| s164k miss | 22, 1, 10, 24, 45, 11 (16.5) | 6, 4, 3, 3, 3, 3 (3) |
| s2500k warm | 0, 0, 4, 0, 2, 4 (1) | 1, 1, 1, 1, 1, 2 (1) |
| s2500k miss | 3, 0, 0, 0, 3, 1 (0.5) | 1, 1, 1, 1, 2, 1 (1) |

* **P1 refuted**, by one frame: the fix's median is 3 in both s164k cells. Its spread is 2–6 where the parent's is 1–45.
* **P2 holds**: the parent's s164k medians are 10.5 and 16.5.
* **P3 holds**: `frames_sent` medians 51 and 51 (warm), 52.5 and 54.5 (miss), 6 and 6 (s2500k). Frame bytes read ÷ sent,
  s164k: parent 1.47–2.12, fix 1.29–1.51.

**The remaining frames, traced** (*added after the count, as the page's outcome table asks*: 6 fix sessions, s164k stop,
warm and miss alternating, as in §Traced; [`websocket-close-mid-fill/split.txt`](websocket-close-mid-fill/split.txt) by
`split.py`, rows `traced-fix-rows.jsonl`). The Close left the client 0.96–1.50 ms after `close()` and the server read it
0.15–0.53 ms later. Of the 1–4 frames read after `close()`, 0–3 were read before the Close left the client, 0–1 while it
crossed, 0–1 after the server read it (the frame in hand). On the parent's three late sessions the same split is 1–3,
18–22 and 0–1. So the count's floor is the client's own millisecond between `close()` and its write, about 2 frames at
loopback pace, which no server change can see; the prediction left it out.

**Verdict, in its scope** (synthetic series, one 4-vCPU container, loopback, one idle session at a time, node's
WebSocket client): the yield ends the wait the trace found. The fill now stops within a frame of the server's read of
the Close, and that read comes 0.15–0.53 ms after the Close is on the wire instead of up to 12 ms. What is still counted
after `close()` is spent before the server could know, so no further fix row: on a real link that share is what the
link carries in the Close's one-way trip, which only an earlier goodbye could save. Not measured: a browser's
`close()`, a loaded server, a real link.

## In plain words

When a reader leaves halfway through a fill over the WebSocket, its goodbye reached the server within a millisecond or
two, but the server sometimes did not look at it for another 10 ms: the part of the server that sends frames kept the
part that listens from getting a turn, and went on reading and sending up to 45 frames nobody would see. The server
now pauses for a moment after each frame so the listener can run. Counted 6 times in each of 4 cells against the
unchanged server, the frames read after the reader left fell from medians of 10.5 and 16.5 to 3 on the smaller frames,
and the worst case from 45 to 6; on large frames both were already about 1. The last 2 or 3 are read before the
goodbye has even left the reader's machine, so nothing on the server can save them. Everything here is counted, not
timed, on synthetic series in one cloud container, over loopback, with one reader at a time.
