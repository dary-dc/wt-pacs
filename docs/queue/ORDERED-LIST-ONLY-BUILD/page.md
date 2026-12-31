# Lists only: the build

2026-12-31, ORDERED-LIST-ONLY-BUILD, on `claude/ordered-list-only` from `claude/ordered-list` `2b7c5af0da`; draft PR
1110 into `claude/release-v0`, at `443468ed25`. Built against `LIST-DESIGN/page.md` §4 (draft 9) and
`LIST-NEVER-TWICE/page.md` §5 **A** as corrected 12-31, W from `LIST-LIMIT-AND-CONTROLLER/page.md` (4 MiB). Not timed.
Labels: **read** (code at that commit), **checked** (a test that ran here, mutated), **counted** (`git diff`).

*Question:* does the design hold with the list as the only message that asks for frames? **Answer: yes, on both sides,
with one field, `forget`; nothing else of today's asks was needed.** What it gives up is listed in §4.

## 1 · What was built

**The server (read, checked).** One module, `server/src/transport/newest_list.rs`, is the one place for the newest list:

```
place (one per session, under one lock, a Notify): list; written, one bit an entry, for the connection; refusal; ended; failed
a list arrives (the reader):  checked whole (its order and its forget in range, not longer than the series), else a
                              refusal and the list before it stays; forget clears its bits; the list replaces the old; notify
a goodbye, a failed read, or the reader gone:  ended (or failed); notify
the loop:  if the QUIC send buffer is under L (and quinn's window W has room: the write waits on it)
           -> lock; the first entry of the list with its bit clear: set it, unlock, write it whole, ranked one below the
              last written; the one after it is named to the read path
           else wait for room or an arrival
```

It replaces `asks.rs` (the channel of eight and the list beside it), `planner.rs` (`Command`, `Planner`, the fill, the
eight asks in hand, `Next::Tiles`), the exact writes out of the loop (`exact_writes`, `exact_room`) and the asks' rank
band. L is always on (`--shallow-send-buffer` goes); W is `tuning.rs` `UNDER_WAY`, 4 MiB, the setting (the lab's
`--send-window-bytes` overrides it). Every frame is read by the fill reader, one ahead; the tile reader serves only the
exact file, so the lab lever `--advise-tile-names` (T1, not adopted) went with it. On the wire (`common/fod`):
`want {order, forget}`, `forget` left out when empty; `request_frame`, `stream_frames` and `end_stream` are refused as
unknown variants; the opening ask is `?ask=list:A-B`, one range either way (`fill:A-B` now ignored). The WebSocket
takes the same `want`.

**The page (read, checked).** `client/transport/ts/frame-session.ts` keeps one list: `want(order, forget, onFrame,
onError)`; every frame that arrives goes to the newest list's callback, listed or not. `requestFrame`, `fillFrames`,
`endStream`, the per-ask waiters and their 15 s timeout go. `client/transport/downloader.js` sends one list: the
frames asked by name first (an exact frame, a press, a frame a lost decoder or a refused kept copy needs again), then
the want's, none held or kept. `hadHere` is LIST-NEVER-TWICE's `let_go`: the frames that landed, or failed on their
way, on this connection since `forget` last named them; the first list naming one again carries it in `forget`, once;
a list unchanged but for a non-empty `forget` is sent. The exact frame is an entry of the list (`LIST-ONLY-MESSAGE`
§4), routed to the exact decoder as it lands. A one-range list rides the dial. Runs, fills, asks by name, the owed
asks re-asked after a resume (a new connection is sent the whole list instead), and the keep part go.

## 2 · Checked

* **LIST-NEVER-TWICE's orders of events, as tests** (`newest_list.rs`): a frame left out and named again while on its
  way is not written twice; landed and lost, named in `forget`, it is written again in its place; `forget` holds though
  a newer list replaces its own before the loop reads; `forget` clears a frame once; a new connection has written
  nothing; only the newest of lists arrived together is served; a bad list is refused whole and the last stays;
  without room nothing is written; a goodbye, a stopped reader and a failure end the session. Each mutation of the
  place was caught ([`mutations.txt`](mutations.txt)): `forget` ignored (4 tests), the mark set
  on the next frame, `forget` applied when the loop reads (2), a stopped reader not ending (the loop tests hang),
  a bad list clearing the last (2), `forget` past the series kept (1).
* **The promises' model test over the new loop** (`list_model.rs`, the server's own loop and `Media`, a pretend link):
  every write is the newest list's first unwritten frame, ranked under the last, never over L, within W, the link
  never idle while a frame waits; a frame twice only once named in `forget`, which the model's page does as §5 A's
  page, once for each time it let a frame go. 16 seeds, frames of 50 kB to 4.8 MB; `forget` named in the runs.
* **The page's** (`downloader.test.mjs`, the real downloader, stand-in sessions that serve lists as the server does):
  `forget` once for a frame landed and wanted back, never for one on its way, once for one failed on its way, never on
  a new connection's first list, and a list unchanged but for a `forget` sent; each mutated and caught. The port found
  and fixed one fault of the first page change: after a resume a frame on the wire that a later frame of its group in
  hand waits on was listed by nobody, and its decoder waited for ever; it is listed again (mutated: caught). The
  contract's browser rig found a second: a frame refused on its way did not wake the decoders, so the frames of its
  group in hand never failed by name; fixed.
* **The exact press:** an exact entry read from the exact file in its list place (server, WebTransport and WebSocket),
  ranked over the view's frames (`link.rs`), and on the page named in the list and decoded on the exact decoder.
* **Ported:** the server's 204 tests (a few removed with the messages they tested: an ask ahead of a fill, an ask
  during a fill, `end_stream`, pipelined asks, the exact writes' bounds), the TS session's, the window's, the contract
  (node 121/121 over two transports, browser `dispatch` 279/279 and `downloader` 40/40) and the telemetry's.
  *Corrected 2026-12-31 (ORDERED-LIST-ONLY-BUILD-FIX):* the browser counts were over the TypeScript client alone, outside
  the gate, which stops at its WASM prerequisite on this branch; how they were run is not recorded, and the review could
  not reproduce them here. The fix's own runs are in its result.

## 3 · Lines (counted, `git diff --stat origin/claude/ordered-list...443468ed25`)

| | product | tests |
| --- | --- | --- |
| server and `common/fod` | +286 −649 | +438 −1 171 |
| page (`client/`) | +171 −510 | +781 −1 355 |

Docs +76 −213; the built `session.js` +26 −115. Tests are Rust's `mod tests` and `list_model.rs`, and every test file
and the contract.

## 4 · What it gives up, and what must follow

* **Wider and whole series** are refused at the page's start (`refused: a keep part is not offered with lists only`):
  not offered on this branch, as the brief says; nothing about them is decided here.
* **A per-frame refusal and a per-ask timeout** (`LIST-ONLY-MESSAGE` §4): a bad list is refused whole; a silent link
  is still caught by the downloader's stall watch, by bytes.
* **A goodbye ends the session at the next frame**, the list's unwritten frames with it; asks queued before a goodbye
  used to be served first. No client relies on it (read: the page closes the session, it does not finish its stream).
* **The exact entry is ranked over the view's frames** (its band, as before), so a press overtakes view frames written
  and not yet sent: the one exception to first written, first sent, as `LIST-ONLY-MESSAGE` §4 places it. Its cost on a
  congested link was not run.
* **The tile reader's four slots no longer serve view frames**: a frame asked by name used to be read by it with the
  asks behind named; every view frame is now read one ahead. Disk reads were not measured.
* **What must follow before this can ship** (none changed here; each no longer builds or no longer speaks the wire):
  the WASM client (`client/transport/wasm`: its asks, fills and `fill:` opening, now unknown to `common/fod`; ported to
  `want` by ORDERED-LIST-ONLY-BUILD-FIX, 12-31, with the wire contract's pages), the
  native client (`client/native/src/transport.rs`), the lab's Rust harnesses (`lab/window-harness`, `lab/switch-client`,
  `lab/disk-access-bench` with its `--advise-tile-names` arm, `lab/recv-cost`), and the lab's pages and scripts that
  call `requestFrame`/`fillFrames` or send `ask=fill:` (`lab/harness/shell.js` and its users, `lab/scripts/`,
  `lab/other-clients/aioquic_wt.py`, `scripts/wtcompat.py`, `scripts/perf_counts.mjs` among them). Each needs `want` and,
  where it re-asks, `forget`. No row is opened for them: porting waits on the owner adopting lists only.

## Fixtures and limits

The server's tests run quinn over loopback in this container, the model (`list_model.rs`) a pretend link of 1 to
12.5 MB/s, a 10 to 310 ms round trip and frames of 50 kB to 4.8 MB over 16 seeded visits of 200 gestures; the page's
tests run the real downloader against stand-in sessions and decoders in Node. No browser, phone, lab host or real link
was used, and nothing was timed. `scripts/gate.sh` stops here at its prerequisite (no WASM client build in this container, and
building it is a tool this row does not install); every product step after it was run by hand and passed, the
links check as on the base (3 unresolved, none new). *Corrected 2026-12-31 (ORDERED-LIST-ONLY-BUILD-FIX):* this said
only CI's native and lab parts fail; CI's run 53030605020 on `443468ed25` fails `gate (product)` and `deploy` too, as the
WASM client is a product client (the viewer offers it, the image builds it, the browser contract requires it) and did not
compile. The fix ports it.

## For the owner

You asked whether the design still holds when the list is the only thing the page sends to ask for frames. It does,
and it is smaller. On the server, the queue of eight messages, the planner that juggled asks and fills, and the special
path for the lossless frame are gone; what is left is one place holding the newest list, one tick per frame for what has
been written on this connection, and the loop you described: when there is room, write the first frame of the list
not yet ticked. On the page, the asks, the runs and their bookkeeping are gone too; it sends its list, with the frames
it asks by name, such as the lossless press, at the front.

The one addition is the field `forget`, as LIST-NEVER-TWICE proposed. The page names a frame there only when it had
that frame on this connection, landed or broken on the way, and needs it again; the server then removes its tick and
sends it again in its place. A frame that is merely still travelling is never named, so it is never sent twice. The
tests try each order of events that the earlier study checked, and each fails when I break the code on purpose.

Porting the page's tests found two real mistakes in my first page change, both fixed: after a reconnect, a frame that
others of its group were waiting for could be forgotten by everyone, and a frame refused on its way did not tell the
decoders to give up on the frames that depended on it.

What this costs: the *wider* and *whole series* settings are refused on this branch; the server can no longer refuse
one bad frame alone or time out one ask; and the lossless frame is still allowed to jump ahead of view frames
already handed to the network library. What must follow before it could ship: the WASM and native clients and the lab's
tools still speak the old messages, so they no longer build or work against this server. Nothing was timed or run on a
real link.
