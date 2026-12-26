# What a moved connection waits for after both networks were down

Question, 2026-12-26: in [`reconnect-after-a-loss.md`](reconnect-after-a-loss.md) §9, kind `both` in a fill, the moved
connection's next frame came 0.42 s after the reconnect's at the median (14 of 15 pairs). (1) What makes the moved
connection wait? (2) Which of §6's and §9's move results were taken on the branch of quinn that keeps the path's state,
and what would a new address do in each?

**The decision.** Whether "the first version reconnects" rests on a property of moving, on a defect of ours or quinn's
that can be mended, or on the rig. If the wait is a mendable defect, the 0.42 s is struck from §9's case against the move
and a fix row is written; if it is the rig, §9's `both` verdict is scoped to it; if it is a property of moving, §9 stands.

## 1 · Theory from the source (written and pushed before any run)

Sources, read 2026-12-26 by the session that runs the trace: quinn-proto 0.11.19 from crates.io with this repository's
three patches applied by `scripts/patch_crate.sh quinn-proto` (line numbers are of the patched files); RFC 9000 and
RFC 9002 from rfc-editor.org. *Read* means quoted from those; *derived* means computed from what is read.

**The rig, as §9 ran it.** The server binds `127.0.0.1`; the emulator's Wi-Fi (`10.0.2.16`) and cellular (`10.0.2.15`)
both leave through the emulator's one user-mode NAT on the host, so every datagram reaches the server from `127.0.0.1`
and a new client socket shows only as a new port (*derived* from the workflow's `--bind 127.0.0.1` and the client's
`src=` rows; the server's own `migration initiated` line was not kept in §9's rows).

**The two branches** (`connection/mod.rs` 3078–3080, *read*):

```rust
let (ip, prev_ip) = (remote.ip().to_canonical(), self.path.remote.ip().to_canonical());
let mut new_path = if ip.is_ipv4() && ip == prev_ip {
    PathData::from_previous(remote, &self.path, self.path_counter, now)
```

`from_previous` (`paths.rs` 120–121) keeps `rtt: prev.rtt,` and builds the pacer from it,
`pacing: Pacer::new(smoothed_rtt, congestion.window(), prev.current_mtu(), now),`, and clones the controller (116). Any
other address takes `PathData::new` (`paths.rs` 72, `rtt: RttEstimator::new(config.initial_rtt),`, 333 ms by
`config/transport.rs` 384) with a new controller at its initial window. RFC 9000 §9.4 allows the first only for a port:
"an endpoint MUST immediately reset the congestion controller and round-trip time estimator for the new path to initial
values [...] unless the only change in the peer's address is its port number", and it says "Packets sent on the old path
MUST NOT contribute to congestion control or RTT estimation for the new path."

**The server's state, step by step, through a 5 s outage during a fill and the move** (*read* unless marked):

1. *The cut.* The server is sending frame N; every packet in flight from then on is lost. The client's last ACK may
   be lost with them: it is sent up to `max_ack_delay` (25 ms) after the packets it covers.
2. *The outage.* No ACK comes. The loss timer fires as PTOs, each doubling: `let backoff = 2u32.pow(self.pto_count.min(MAX_BACKOFF_EXPONENT));`
   (`mod.rs` 1840). With a PTO base near 0.1 s, probes go at about 0.1, 0.3, 0.7, 1.5 and 3.1 s, the next near 6.3 s
   (*derived*). All are lost. `pto_count` lives on the connection, not the path, so a move does not reset it.
3. *The client moves* (both networks back, the client binds cellular): `local_address_changed` (`mod.rs` 3116) changes
   its connection ID and sends a PING. The packet carries its ACK ranges.
4. *The server reads that packet's frames first, and only then migrates*: `if remote != self.path.remote` (3051) …
   `self.migrate(now, remote);` (3062) comes after the frame loop. So the ACK is processed on the **old** path. If it
   newly acknowledges the packets of step 1 whose ACK was lost, it is an RTT sample (RFC 9002 §5.1: "latest_rtt =
   ack_time - send_time_of_largest_acked"; `mod.rs` 1547–1548), of about the outage, ~5.1 s, with the ACK delay capped at
   25 ms. The estimator takes it whole: `self.smoothed = Some((7 * smoothed + adjusted_rtt) / 8);` (`paths.rs` 348).
   From a smoothed RTT `s0` of tens of ms, smoothed becomes about 0.64 s + 7/8·`s0`, and the variance about 1.3 s
   (*derived*). The same ACK resets the backoff: `self.pto_count = 0;` (1559, the server always passes the check above it).
5. *The migration.* **Kept branch** (one address): `from_previous` copies that RTT and builds the pacer on it.
   **New branch** (a new address): the sample stays on the old path's estimator; the new path starts at 333 ms and the
   initial window, `K_MAX_INITIAL_CONGESTION_WINDOW * BASE_DATAGRAM_SIZE` (`congestion/bbr/mod.rs` 534, 648: 200 datagrams) (*read*). Either way `in_flight` starts empty, the path
   is not validated, and a PATH_CHALLENGE is queued; `Timer::PathValidation` is set to
   `now + 3 * cmp::max(self.pto(SpaceId::Data), prev_pto)` (3111), several seconds on the kept branch (*derived*) but
   only a fallback: it is stopped by the PATH_RESPONSE (2842), one round trip later.
6. *Until the PATH_RESPONSE.* Sending is bounded three times over what came from the new address:
   `!self.validated && self.total_recvd * 3 < self.total_sent + bytes_to_send` (`paths.rs` 160); ACKs do not reach the
   controller: `if info.ack_eliciting && self.path.challenge.is_none()` (`mod.rs` 1615). One round trip, ~1 ms here.
7. *The lost data.* The first ACK of a packet sent on the new path newly acknowledges a number at least 3 above every
   packet of steps 1–2, so they are all declared lost by the packet threshold (1733) and their stream data is queued again.
   Because they were sent on the old path, `remove_in_flight` returns false for them (`paths.rs` 182) and the loss is no
   congestion event (`let lost_ack_eliciting = old_bytes_in_flight != self.path.in_flight.bytes;`, 1811).
8. *Sending again.* Every datagram is paced: `let smoothed_rtt = self.path.rtt.get();` (626) and
   `let new_tokens = window as f64 * 1.25 * elapsed_rtts;` (`pacing.rs` 92), so the rate is 1.25 × window / smoothed RTT.
   **Kept branch**: a smoothed RTT of ~0.64 s against tens of ms before cuts the rate by that factor (*derived*), and it
   recovers only as later samples pull smoothed back, (s − s0) shrinking by 7/8 per sample, so about 20 samples to come
   within a tenth of the excess (*derived*): the frame in flight crawls at first. **New branch**: the first sample on the
   new path (the PATH_CHALLENGE's ACK, ~1 ms) sets smoothed outright (`paths.rs` 350, `self.smoothed = Some(self.latest);`), so
   the pacer is right after one round trip; the rest is BBR's startup from 240 kB, which on a 20 Mbit/s link of ~1 ms
   is already above the path's BDP (*derived*). The loss timer on the kept branch is set from a base near 0.64 + 4 × 1.3 s,
   so a tail loss there would wait seconds (*derived*); the time threshold, `rtt.mul_f32(self.config.time_threshold)` on
   `conservative()` = max(smoothed, latest) (1705, `paths.rs` 321), is ~5.7 s, so only the packet threshold detects loss.

**Why the reconnect does not wait** (*derived*): its new connection measures its round trip in the handshake and has no
outage in its estimator.

**Candidate causes, and the trace row that refutes each** (server trace `quinn_proto::connection=trace`, the client's rows):

| cause | predicts | refuted if |
| --- | --- | --- |
| C1 the stale ACK's RTT sample, kept by `from_previous`, slows the pacer | the client's first packet after the move acks a packet sent before the cut, not acked before; a smoothed RTT ≥ 0.5 s after it (recomputed from the trace's send and ACK times); `blocked by pacing` lines dense in the first ~0.5 s after `migration initiated`; the frame's bytes arriving below line rate, then at it | the first ACK after the move newly acks nothing sent before the cut, or no `blocked by pacing` in that half second |
| C2 the PTO backoff carried across the move | a `PTO fired` with a high count after `migration initiated`, before any data | `pto_count` is reset by the first ACK (step 4): no `PTO fired` after the move |
| C3 validation or the 3× limit | `blocked by anti-amplification` for more than a few ms; `new path validated` late | `new path validated` within 10 ms of `migration initiated` |
| C4 the window (BBR state cloned, ACKs withheld while validating) | `blocked by congestion control` dominating after validation | none or few such lines in the wait |
| C5 lost data declared late | `packets lost` for the pre-cut packets long after the move | that line within 10 ms of validation |
| C6 the client, not the server | the server sending at line rate while the client's frame arrives late | the server's sends paced or blocked through the wait |

**Predictions.** C1 holds on the kept branch; C2–C6 are refuted. On a new address (the network namespaces below) the
move ties the reconnect within 0.1 s after both down 5 s, and with the router masquerading both networks to one address
(a port-only change, the kept branch) it waits as on the emulator.

**Question (2), by reading.** Every move result in §6 and §9 was taken on the kept branch: one NAT, one server address,
every kind (*derived*, as above). What the source says a new address would do in each (*derived*, not run):

| kind | kept branch (as run) | a new address (`PathData::new`) |
| --- | --- | --- |
| `lost` (§6, §9) | no outage; RTT and window kept | 333 ms and the initial window until the first round trip on the new path, then the path's own |
| `back` | the old path alive; RTT and window kept | the same reset at Wi-Fi's return; one round trip at the 333 ms pace, a few rounds of startup from 240 kB |
| `silent` | an outage of 10–20 s, so a stale sample of that size if the last ACK was lost: C1, worse | as `lost` |
| `both` | C1 | as `lost` |
| `port` | a port change, also the kept branch on a real network (a NAT's rebinding is what the rule is for) | — |

On a phone, a change from Wi-Fi to mobile data brings a new address; the kept branch is what this rig and a NAT's
rebinding take.

## 2 · The run (pre-registered here, before any counted try)

One workflow, `.github/workflows/move-after-an-outage.yml` on `claude/reconnect-move-by-case`, two jobs, run once:

* **`emulator`**: §9's `both` kind as §8 registers it (the same image, NAT, cut, series of 60 frames of 607 232 B and
  20 Mbit/s shaping), the fill cycle, reconnect and move only (the page is not traced), 6 rounds in seed 20261226's order,
  the server with `RUST_LOG=quinn_proto::connection=trace`. Read: each try's added wait as §8's metric, and each move's
  server trace from 0.5 s before its `migration initiated` to its frame's end.
* **`namespaces`**: `lab/switch-client/emulated.py`'s three namespaces (`migration-arms-emulated.md` §The run: netem 20 ms
  on Wi-Fi and 40 ms on cellular each way, 50 Mbit/s, no loss), a new cell `both`: both networks' addresses and routes
  removed for 5 s, then cellular back as the default (a new address at the server); the fill of
  `dbts_a1-q8-g8-cut`'s 56 frames; arms D1 (reconnect) and E-os (move), 8 rounds in seed 20261226's order; once
  plain (a new address: the new branch) and once with the router masquerading both networks to its own address (a port
  change: the kept branch). The server traced the same way.

What refutes the predictions is the table above. A try whose cut or start fails is void and named. Nothing here is a
phone's time; the namespaces' times are compared only between arms interleaved on one runner.
