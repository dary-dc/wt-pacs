# After a network change, is the old connection still filled, and does closing it on drop end that?

Opened 2026-12-24 by the session that builds the fix; the page pushed before the counted run (its commit is the run's
parent's). Behaviour on one emulator, no time from it is a phone's.

## The decision

Whether the Rust session (`client/native/src/transport.rs` `Session`) closes its connection when it is dropped, which is
how the three trial apps (`lab/compose-app/core`, `lab/rn-app/core`, `lab/flutter-app/core`, each `sessions`) stop the
old downloader 2 s after a network change.

* The server's bytes after Wi-Fi's return go to the **old** connection: the cause is confirmed; the fix is kept if the
  closed tree's change visit sends at most 1.06 bytes for each its twin sends.
* They go to the **new** connection (asked again, or asked twice): the cause is another; the fix is not claimed, and
  the page names what sends them.

## The cause, read from the code (theory)

`connect` spawns `media(connection.clone(), …)`, which waits on `accept_uni` for as long as the connection lives. Dropping
the `Session` drops its handle, its control stream and its event channel, but `media`'s clone keeps the connection open;
quinn closes a connection implicitly only when every handle is gone. The dropped control stream is finished, and the
server, which finishes what a session asked before it ends (`server/src/transport/server.rs` `drive`: "outstanding
finishes get their grace"), goes on sending the fill on a path that is still up. At Wi-Fi's loss the old path is dead
and nothing more reaches it; at Wi-Fi's return the old session is on cellular, still up, so the excess lands there.

The fix, the simplest form: `impl Drop for Session` closes the connection (`close`, application code 0). The loops
stay as they are, in the three trials and wherever else a `Session` is dropped. Nothing else changes.

## Predictions (theory)

| tree | change visit, after Wi-Fi's return | change ÷ twin |
| --- | --- | --- |
| measured (`91cd4ac4e`, PR 806's) | two connections carry bytes, the old one 20–35 MB of them, for tens of seconds | 1.37–1.49, as PR 806 measured |
| closed (the same, `transport.rs` from this branch) | the old connection's bytes stop within ~2 s of the word (the grace), under 2 MB | at most 1.06 |

Refuted if the measured tree's excess is on the new connection, or the closed tree's ratio is over 1.06.

## The fixture

PR 806's (`docs/app/evidence/change-with-frame-on-wire.md` at `88b308072`, §The fixture, on
`claude/app-change-frame-owed`): `dbts_a1`, 56 frames of 1142 × 1785, 12-bit HTJ2K, one x86_64 Android 16 emulator
(`google_apis`, Pixel 6) on a GitHub Linux runner, the server's leg (port 4433) through a token bucket at the rate that
holds a mean frame 2 s on the wire; Wi-Fi off once 64 KiB of the fill have left, on 20 s later. Its drivers at
`d42cd7d06`, run as written. Added: `tcpdump -Q out` on the runner's loopback, after the bucket, of every UDP packet from
the server's port; `connections.py` sums each client port's IP-level bytes (one port is one connection: the core binds a
new socket for each dial), split at the visit's marks. *As run, the capture kept nothing* (below); the server's own
log counts each connection instead.

**What it lacks.** The emulator's two networks share one host's NAT, not a carrier's; the bucket shapes rate only.

## Protocol

`.github/workflows/change-old-connection.yml`: one runner per tree, both from `91cd4ac4e`'s tree, the closed one with
this branch's `transport.rs` copied over it (the file is the same in both trees but for the fix). Each runs PR 806's 3
pairs in its seeded order `plain change plain change plain change`. Read per change visit: each connection's bytes before
the change, on cellular and after Wi-Fi's return; `verdict.py compose`'s ratio per pair. Misses (a change not on the
wire) reported and not counted.

## Counted run (measured 2026-12-24)

Run `51518379978` at `ad78896b7` (this page pushed at `c42397579` before it), the bucket at 4 844 kbit/s, both trees in
the seeded order. Rows: [`run-51518379978-ad78896b7/`](old-connection-after-change/run-51518379978-ad78896b7/), per tree
`verdict.jsonl` (`verdict.py compose`, from the job's log) and `sessions.jsonl`
([`sessions.py`](../../../lab/app-change-frame/sessions.py) over `host/server.out`). Every change was on the wire; no miss.

**The capture missed.** `tcpdump -Q out` on the loopback kept 0 of the 167 624–236 630 packets its filter matched
(`tcpdump.txt` in the job's artifact), so no connection's bytes are split at the marks. What stands in: the server logs
each connection when it ends, with its datagrams sent and the frames it read for it (`server/src/transport/server.rs`
`report_path`). A datagram here is ~1.47 kB (the twins' bytes ÷ their datagrams, *derived*), so a connection's datagrams
are its bytes to that factor; the split in time is only when each connection ended.

| tree | pair | bytes sent ÷ the twin's (bucket) | datagrams ÷ the twin's (server) | fill, change ÷ twin | the change visit's connections that carried the fill: datagrams, frames, how each ended |
| --- | --- | --- | --- | --- | --- |
| measured | 1 | 1.440 | 1.436 | 167 s ÷ 119 s | 42 511, 50, timed out · 14 116, 23, *writing a frame* · 12 103, 21, *writing a frame*: all three at the next visit's force-stop, 199–201 s after open |
| measured | 2 | 1.592 | 1.584 | 184 s ÷ 119 s | 42 510, 50 · 14 097, 23, *writing* · 19 190, 29, *writing*: 216–219 s |
| measured | 3 | 1.804 | 1.787 | 209 s ÷ 118 s | 44 257 · 9 929, *writing* · 31 494, *writing*: 214 s, the run's end (frames not paired: three lines in one ms) |
| closed | 1 | 1.012 | 1.012 | 120 s ÷ 118 s | 1 226, 9, closed by the client at 7.2 s · 10 085, 19, closed by the client at 31.5 s · 37 175, 44, timed out after the fill |
| closed | 2 | 1.014 | 1.014 | 120 s ÷ 118 s | 1 190, 9, 7.1 s · 10 211, 19, 31.9 s · 37 175, 44 |
| closed | 3 | 1.014 | 1.014 | 120 s ÷ 118 s | 1 196, 9, 6.9 s · 10 233, 19, 31.7 s · 37 187, 44 |

Each twin carried its fill on one connection, 47 800–47 917 datagrams, 56 frames. The two counts agree to 0.02, so
the excess is the server's sending, not the bucket's. The fill times are a runner's, quoted only change against its
twin on the same machine.

**The cause, confirmed.** In the measured tree the change visit's three connections all stay up and are all sent frames
to the end: two were still writing a frame when the app was stopped, 170–214 s after the ask. The frames read for them
add to 94 and 102 (pairs 1 and 2) for 56 needed. With the session closed on drop, the old connections end 2.4–2.6 s
after each network word (*derived*: the word's time in the app put on the runner's clock by the go mark, so up to the
app's poll of it late; the grace is 2 s), the server logging "closed by peer: done (code 0)", and
the change visit costs 1.012–1.014 of its twin, inside the 1.06 asked.

**One correction to PR 806's theory.** That page reads the old connection as dead at Wi-Fi's loss. Here it was not: in
the measured tree the connection dialled on Wi-Fi did not time out but carried frames to the end, and in the closed tree
the client's close of it reached the server. The core's socket is bound to no network, so its packets left by cellular
and the server took the new address as the same connection (the emulator's one host NAT; a carrier's may differ, not
measured).

**Beside the question: the idle re-dials.** In every twin, once the fill is done, the session ends by the idle timeout
(30 s) and the core dials again at once: three to four times per twin, each new connection 10–12 datagrams, never
asked anything, and ended by the server as "accept control bidi: timed out". That is a handshake every 30.5 s for a
reader who is not reading: not wanted as it is. The simplest forms, for the fix row: dial again only when something is
owed, or keep the one session alive with QUIC's keep-alive; which is the cheaper for the reader's next ask is theory
until measured.

## Verdict (scope: one emulator, Compose, the shapes above)

| question | answer |
| --- | --- |
| After a change, is the old connection still filled? | Yes, to the end of the fill: 1.44–1.80× the bytes, the fill 1.4–1.8× as long |
| Does closing the session on drop end it? | Yes: 1.012–1.014× the bytes, the fill as long as its twin's |

Against the predictions: the ratios hold on both trees; "under 2 MB after the word" is not checked, the capture having
missed.

`Session`'s drop closes its connection (`client/native/src/transport.rs`), tested by
`a_dropped_session_closes_its_connection` (fails with the drop removed: the server, not the client, closed it). The
three trials' loops are unchanged and all take the fix through `native-client`; only Compose's was run.

## In plain words, for the owner

When the emulated phone switched networks, the app opened a new connection and asked again for every picture it still
needed, but it never hung up the old connection. The server kept sending the same pictures down the old one too, so a
good part of the series again went out (40 to 80 per cent more) and the download took that much longer. Now a
connection the app stops using is hung up; rerun the same way, the app downloaded 1.01 times what it needed, and the
fill took as long as without a switch. One more waste showed up: an idle app reconnects every 30 seconds for nothing;
a small follow-up row will take it.
