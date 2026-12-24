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

PR 806's (`docs/app/evidence/change-with-frame-on-wire.md` §The fixture, on
`claude/app-change-frame-owed`): `dbts_a1`, 56 frames of 1142 × 1785, 12-bit HTJ2K, one x86_64 Android 16 emulator
(`google_apis`, Pixel 6) on a GitHub Linux runner, the server's leg (port 4433) through a token bucket at the rate that
holds a mean frame 2 s on the wire; Wi-Fi off once 64 KiB of the fill have left, on 20 s later. Its drivers at
`d42cd7d06`, run as written. Added: `tcpdump -Q out` on the runner's loopback, after the bucket, of every UDP packet from
the server's port; [`connections.py`](../../../lab/app-change-frame/connections.py) sums each client port's IP-level
bytes (one port is one connection: the core binds a new socket for each dial), split at the visit's marks.

**What it lacks.** The emulator's two networks share one host's NAT, not a carrier's; the bucket shapes rate only.

## Protocol

`.github/workflows/change-old-connection.yml`: one runner per tree, both from `91cd4ac4e`'s tree, the closed one with
this branch's `transport.rs` copied over it (the file is the same in both trees but for the fix). Each runs PR 806's 3
pairs in its seeded order `plain change plain change plain change`. Read per change visit: each connection's bytes before
the change, on cellular and after Wi-Fi's return; `verdict.py compose`'s ratio per pair. Misses (a change not on the
wire) reported and not counted.
