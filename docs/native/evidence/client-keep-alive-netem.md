# Does a client keep-alive move C0's fill on Wi-Fi lost, where C0 already dies?

*Pre-registered 2026-12-24 23:56 UTC (`1da9f5afc`), before the first counted run, by the session that runs it (it wrote neither the
switch client's flag nor the emulation). The rerun of [`client-keep-alive.md`](client-keep-alive.md)'s cell on the
emulation where C0's fill died ([`migration-arms-emulated.md`](migration-arms-emulated.md)): that page's cell did not
reproduce the case (C0 died in 4 of 20), and its reason, the route back sooner, is corrected there (both emulations add
the route at once). Labels: **source**, **derived**, **measured**, **theory**.*

## The decision

Which keep-alive arm the phone's sitting N runs, if any ([`native-migration.md`](native-migration.md) §5.3); the
decision page's item 2, "against migration with a keep-alive".

| outcome | leads to |
| --- | --- |
| C0 dies in at least 11 of 20 rounds and C0-ka ends `done` in at least 11 of 20 | `C0-ka` (C0 and `--keep-alive-ms 1500`, unbound as C0) joins N's arms in `lab/switch-client/phone.py`, held to C0 but the flag by `phone_test.py`; Sitting 3 gains about 1.2 GB and 48 min |
| C0 dies in at least 11 and C0-ka ends `done` in at most 10 | nothing joins N; a keep-alive does not move an unbound connection here |
| C0 dies in at most 10 | the cell does not reproduce the case either: nothing joins N, and no arm is chosen from an emulation |

## Why this emulation and not a new knob

The choice the brief left open, made here before the page: one knob on `emulate.sh` delaying the route via b, or §1.6's
three arms on `emulated.py`'s Wi-Fi lost fill. No source shows the route's timing sets the two apart: `emulated.py`'s
`switch()` adds the default via `cell` right after Wi-Fi's address goes ("`time.sleep(s_emul)`", `s_emul` 0, *source*),
and C0's fill died there in 19 of 20 at loss 0 (*measured*, `rows/2026-12-22-emulated/runner-cells/runs.tsv`). So the
emulation that already shows the case is reused, and no knob is added.

## The cell

* **The emulation**: `lab/switch-client/emulated.py` as `migration-arms-emulated.md` §The run fixes it — three
  namespaces (client, router, server), netem 20 and 40 ms each way and 50 Mbit/s on `wifi` and `cell`, a table per
  network with an unreachable rule after it; the server `--raw-quic` with its defaults; `dbts_a1-q8-g8-cut`'s 56 frames
  by their sizes; release builds; a fresh connection per run warmed by 8 frames.
* **Cell**: Wi-Fi lost at `S_emul` 0 (`lost-0`), loss 0, a fill (`--ask fill --frames 0-55 --timeout-s 120`), the
  switch at once after the 8th frame is whole.
* **Arms** (`emulated.py`'s `ARMS`, `round --arms C0,C0-ka,E-err`): `C0` = `--mode none --trigger os`; `C0-ka` = C0
  and `--keep-alive-ms 1500` (*NM* §5.3's interval: above the 937 ms pace plus a round trip, 20× under both peers' 30 s
  idle timeout); `E-err` = `--mode migrate --trigger stall` (`--silence-ms` 300, its default).
* **Rounds**: 20, each the three arms in an order shuffled by `random.Random(20261225)` (`order.tsv`).
* **Machine**: GitHub's standard Linux runner (`ubuntu-24.04`, `sch_netem` loaded), all 60 runs on one machine, by
  `.github/workflows/client-keep-alive-netem.yml` on this branch, pushed after this page.
* **Read from each run's rows** by [`keep_alive_rows.py`](../../../lab/switch-client/keep_alive_rows.py) into
  `runs.tsv`: the end (`done`, or `timeout` at the run's 120 s limit); `pings=` on the end row; the resume, the first
  `last_byte` after the `change` row, in ms from it, and in ms from the client's netlink `del_addr` (Wi-Fi lost), one
  origin for every arm (added 12-25 at review: a `change` row is C0's new route but E-err's first send error).

## Predictions

* **C0** (*source*, `migration-arms-emulated.md`: 19 of 20 at this cell, 78 of 80 on Wi-Fi lost): dies in at least 18 of
  20, the connection closed at quinn's 30 s idle timeout and the run ended at 120 s.
* **C0-ka** (*theory*, from source, as `client-keep-alive.md`): ends `done` in 20 of 20, `pings=` one more than C0's
  where it moves by its PING. quinn-proto 0.11.19 re-arms the timer on each packet received
  ("`self.reset_keep_alive(now);`", `connection/mod.rs:1946`); 1.5 s after the last packet from the server a PING leaves
  the unbound socket by the route now via `cell`, the server validates the new address (RFC 9000 §9) and resends. Resume
  about 1.5 s after the change plus the validation and the server's resend (*derived*: 1.5 s to 3.5 s; a check of the
  cause, not a number for a phone). **Refuted** if C0-ka dies in at least 11 of 20.
* **E-err** (*source*, `migration-arms-emulated.md`): ends `done` in 20 of 20, `move` on 300 ms of silence; resume
  below C0-ka's in every round where C0-ka moves by its PING.

Times here are from one runner, quoted only between arms interleaved on it; **no time from here is a phone's**. A run
that fails to start (the harness, not the arm) is reported, not rerun. *Where the host
saturates*: `cpu.tsv` per second; nothing is claimed from a second above 80 % on any core.

## Results, 2026-12-25

**Measured**, 20 rounds × 3 arms, 60 runs, on one GitHub standard Linux runner (4 cores, AMD EPYC 9V74, kernel
7.0.0-1020-azure, `sch_netem`), CI run 51690059903 at `b231eb140` (the page, the driver and the workflow), release
builds. Every run started and exited 0; none was rerun. The order is the seed's. **Where the host saturates**: not
reached, no core above 8 % busy in any second (`cpu.tsv`). Rows, `order.tsv`, the router's captures and `runs.tsv`:
[`rows/2026-12-25-keep-alive-netem/`](../../../lab/switch-client/rows/2026-12-25-keep-alive-netem/); the run's artifact
expires 2027-03-24.

| arm | ends `done` | resume after Wi-Fi lost, ms (between arms here only) | `pings=` | first datagram from `cell` at the router, ms after Wi-Fi lost; IP length |
| --- | --- | --- | --- | --- |
| C0 | **20 of 20** | 243–279 | 4 in all 20 | 109–134; 69–72 bytes |
| C0-ka | 20 of 20 | 241–277 | 4 in all 20 (no PING of its own) | 110–131; 69–71 bytes |
| E-err | 20 of 20, each `move socket=1` | 243–278 | 5 in all 20 | 109–137; 58 bytes |

*Corrected 12-25 at review.* The resume column *was* "after the change": 242–278, 239–275 and 168–190 ms, each from its
arm's own `change` row, which is C0's new route (about 1.5 ms after Wi-Fi lost) but E-err's first send error (67–96 ms
after it), so it compared two clocks; it is now from the client's `del_addr` for every arm (`resume_from_lost_ms` in
`runs.tsv`). The capture column *was* "first datagram from `cell`, ms after Wi-Fi lost" with "bytes": the capture is
the router's `r-srv`, so it is when the datagram reached the router, after `cell`'s 40 ms on the client's side, and the
length is the IP packet's (UDP payload 41–44 and 30).

* **The predictions.** C0 missed: it died in 0 of 20, not at least 18. C0-ka held (`done` 20 of 20), but its keep-alive
  never fired: it moved as C0 did, before its 1.5 s. E-err held on `done`; on the one origin its resume was below C0-ka's in 8 of 20 and C0's in 13 of 20, the three arms
  within 241–279 ms: a tie on this cell, not a lead for migration (*was* "below C0-ka's in all 20", from each arm's own
  `change` row).
* **The case is gone, not only from this cell.** The same driver, cell and arm killed C0's fill in 19 of 20 on 12-22
  (`migration-arms-emulated.md`, at `b76b09bcc`); here, at `b231eb140`, in 0 of 20. Between the two the switch client
  changed (19 commits under `lab/switch-client/src`) and the server gained the quinn-proto patch that keeps a new BBR out of
  ProbeRtt at its start (`ad291e2c1`); which of them, if either, moved C0 is **not tested**. The runner's processor differs
  too (Intel on 12-22).
* **What moved C0** (*theory*, from the captures: QUIC's payload is not read): in every C0 run the client's first datagram
  from `cell` reached the router 109–134 ms after Wi-Fi lost (*measured*), so it left the client about 69–94 ms after
  (*derived*, less `cell`'s 40 ms), small, before any keep-alive could fire (*was* "left 109–134 ms after"). E-err's
  first send error came 67–96 ms after Wi-Fi lost: the same probe, failing on E-err's bound socket and leaving by `cell`
  on C0's unbound one (*theory*, consistent). That is near one probe timeout
  of the old path (a 40 ms round trip, its variance and quinn's 25 ms ACK delay), so the client had something
  ack-eliciting in flight (a flow-control credit, say) and its probe left by the route now via `cell`; the server then
  validated the new address (`migration initiated` in `server.log`) and resent.

**Verdict, as pre-registered: the third row.** C0 died in 0 of 20, at most 10: the cell does not reproduce the case,
so nothing joins N, and no arm is chosen from an emulation; N runs `--arms D1,E-os` as before. *Scope:* this emulation
(three namespaces, netem 20 and 40 ms each way, 50 Mbit/s, loss 0, the route back at once, the switch at the 8th
frame), quinn-proto 0.11.19 as patched at `b231eb140`, the server's defaults, release builds, one runner; not a phone
and not a radio. What it does show: on this build a fill crossing Wi-Fi lost moved C0 by itself in 20 of 20, so
`migration-arms-emulated.md`'s "C0 is a dead arm during a fill on Wi-Fi lost" holds at its commit and is not
reproduced at this one.
