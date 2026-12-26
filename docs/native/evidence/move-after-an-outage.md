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

## 3 · Results, 2026-12-26 (measured)

Run 51965157404 at `c881a026f` (the protocol above pushed at `3a9a7d381`, before it): the emulator job and the
namespaces' new-address job. Its masquerading job failed at its `nft` rule before any try (a fault of the harness, no
try made); fixed and run alone as 51967928596 at `f15642c24`, nothing else changed. No try void or failed: 12 of 12 on
the emulator, 32 of 32 in the namespaces, every frame whole. Read by
[`lab/reconnect-by-case/trace_read.py`](../../../lab/reconnect-by-case/trace_read.py) (the RTT samples recomputed as
quinn's estimator takes them, per path; tested) and `by_case.py read`.

**Fixtures.** *Emulator*: one GitHub `ubuntu-24.04` runner with KVM, the Android 16 image of §9, the release's
`series-server --raw-quic` at `2c2fc1849` traced, this branch's `switch-client`, 60 frames of 607 232 B, 20 Mbit/s
server to client, kind `both`, fill only, 6 rounds; the runner's CPU not sampled. *Namespaces*: one `ubuntu-24.04`
runner a job (4 vCPUs, the busiest core at most 8 % in any second: far from saturating), this branch's server and
client, netem 20 ms (Wi-Fi) and 40 ms (cellular) each way at 50 Mbit/s, no loss, `dbts_a1-q8-g8-cut`'s 56 frames of
72–88 kB, 8 rounds. Rows: [`move-after-an-outage/`](move-after-an-outage/) (`emulator-51965157404/` with the trace
within −0.5 to +1 s of each return, `namespaces-new-51965157404/`, `namespaces-nat-51967928596/`, each with its
`trace-read.jsonl`; the full emulator trace is left in the run's artifact).

**The emulator, the move's six tries** (measured, from the trace; the reconnect's six beside them):

| | move | reconnect |
| --- | --- | --- |
| added wait, median (range) s | 5.59 (5.30–5.85) | 5.05 (5.04–5.08) |
| move − reconnect, by round | +0.50, `by_case.py`'s lower median of the six (their midpoint +0.54), (+0.24 to +0.79), 6 of 6 at +100 ms or more: **longer**, as §9 (+0.42) | |
| server's address for the client | `127.0.0.1`, a new port: `from_previous` in 6 of 6 | a new connection |
| first ACK after the return newly acks a packet sent before the cut | 6 of 6: an RTT sample of 4.99–5.03 s | — |
| smoothed RTT, before → after that sample | 8–35 ms → 631–655 ms | — |
| smoothed back within 2× its value before | 0.33–0.91 s after the return | — |
| `new path validated`, pre-cut packets `packets lost` | 0.7–2.7 ms, 0.65–2.6 ms after the return | — |
| `PTO fired` after the return | none | — |
| in the first 0.5 s: `blocked by pacing` · `by congestion control` | 15–108 · 0 (41 in one) | — |
| bytes sent in the first 0.5 s | 73–534 kB | 1.22–1.40 MB (the link's 1.25 MB) |

In try 1, for one: the last ACK before the cut covered packet 5269; packet 5277, sent 15:09:22.316, was first acked by
the PING the client sent on cellular, received 15:09:27.348 with an ACK delay of 5.0 s reported (capped to 25 ms by
quinn, as RFC 9002 §5.3 asks: "MUST use the lesser of the acknowledgment delay and the peer's max_ack_delay").

**The namespaces** (measured; move − reconnect, 8 pairs each):

| address at the server | branch | move − reconnect, median (range) | first sample after the return |
| --- | --- | --- | --- |
| new (`10.1.0.2` → `10.2.0.2`) | `PathData::new` | −0.010 s (−0.019 to −0.003): **within 0.1 s**, 8 of 8 | the new path's own, 81 ms, in 7 of 8; in try 0 a 5.09 s sample was taken on the old path and left there, and that move tied too |
| masqueraded (`10.9.1.1`, a new port) | `from_previous` | −0.015 s (−0.021 to −0.014): **within 0.1 s**, 8 of 8 | 81 ms in 8 of 8: no stale sample, so nothing slowed; the kept window sent 1.90–1.97 MB in its first 0.25 s against 0.61–0.63 MB for the reconnect's slow start |

The stale sample needs the client's last ACK before the cut to be lost. On the emulator, Wi-Fi going off takes the
interface down and every queued ACK with it (6 of 6). In the namespaces the address is removed but the link stays up,
so the last ACK already queued still leaves, and the stale sample came in 2 of 32 tries (one move on the new address,
one reconnect's old connection). This was not foreseen, and it is why the masqueraded move did not wait.

**Each candidate, by its refuting row.** C1 **holds** on the emulator: the stale ACK in 6 of 6, a smoothed RTT 19 to 76
times its value before, pacing the only block, and 73–534 kB sent in 0.5 s where the link carries 1.25 MB. C2 refuted
(no `PTO fired` after any return: the first ACK resets the backoff). C3 refuted (validated within 3 ms). C4 refuted
(no congestion block but in one try). C5 refuted (the pre-cut packets lost within 3 ms). C6 refuted (the server was the
one held back). On a new address the stale sample stays with the old path and the move ties the reconnect, as
predicted. The prediction that the masqueraded move would wait as on the emulator is **refuted as written**: it waits
only when the stale sample comes, which that cut rarely made.

**Verdict, scoped to these rigs.** (1) The moved connection waits because the first ACK after an outage gives quinn a
5 s RTT sample, which RFC 9002 §5.3 tells it to keep ("such as scheduler latency at the peer or loss of previous acknowledgments." and "Therefore, these extra delays are
considered effectively part of path delay and incorporated into the RTT estimate."), and on a port-only change `from_previous` keeps that estimate, so the pacer sends 6–43 % of what
the link carries (73–534 kB of 1.25 MB) in the first half second, until later samples pull the estimate back. It is a property of quinn's estimator after an outage on a
kept path, not of moving, and it can be mended in our quinn-proto patch. (2) Every move result of
[`reconnect-after-a-loss.md`](reconnect-after-a-loss.md) §6 and §9 was taken on the kept branch: one NAT, one server
address (the trace: `127.0.0.1` with a new port at all 15 `migration initiated`, the 6 moves' 12 and the reconnect's old
connection in tries 3, 6 and 11). A change from Wi-Fi to mobile data on a
phone brings a new address, which takes the other branch and is immune. So §9's 0.42 s after both down is the rig's
and quinn's, not the move's: struck from the case against moving. The same sample would slow any connection that
survives an outage on the same address and port (§9's `silent`, a NAT's rebinding), the reconnect's too; that is not
measured here.

**The fix** (a defect the server pays for, so its fix and that fix's review are queued in the work ledger): the simplest form, one condition in the quinn-proto patch's `on_ack_received`, takes no RTT
sample when the ACK delay the peer reports exceeds the current PTO, so an ACK held across an outage says nothing about
the path. It removes the crawl after every outage on a kept path. It departs from RFC 9002 §5.3's guidance (not a
MUST), so the fix row measures it on §9's `both` and `silent` before it is kept.

**For the owner, in plain words.** After both networks dropped for 5 seconds, the variant that moves its connection
was half a second slower than the one that opens a new connection. The trace shows why: when the connection came back,
the first acknowledgement from the phone was for data sent before the outage, so the server concluded the network had
a 5-second round trip and slowed its sending to a crawl for about half a second. This happens only when the server
sees the same address afterwards, which our emulator always produced because both its networks share one address.
On a real phone, mobile data has another address, the server starts fresh, and the two variants tie, as they did in
our second test. So that half second was a fault of the test rig and of the network library, not a cost of moving. It
can still hit a connection that survives a short outage on the same network, which is why a fix is queued.

## 4 · Wi-Fi back in a fill with a new address (pre-registered 2026-12-26, before any counted try)

**The decision.** [`reconnect-after-a-loss.md`](reconnect-after-a-loss.md) §9's one gain of moving, Wi-Fi back in a fill
(the move 0.20 s shorter, 15 of 15 pairs), was taken with one address at the server, the kept branch (§1). With a new
address, is the move still shorter? **Shorter** by §8's rule: the gain stands, and it is the price of building the move
later. **Within 0.1 s or not decided** with its median within ±0.1 s: no measured case is left for the move, and the first
version's "reconnect first" rests on that. The control must come out **shorter**, §9's sign; if it does not, this rig does
not stand for §9's case, and the new address's verdict is not read as the answer.

**Theory** (quinn-proto 0.11.19 patched, as §1; *read* is quoted, *derived* computed from it):

* Both branches start the new path unvalidated, `validated: false,` (`paths.rs` 83 and 126), so until the
  PATH_RESPONSE, one Wi-Fi round trip, both send at most three times what came from the new address
  (`paths.rs` 160), and "the congestion window will not grow until validation terminates" (`mod.rs` 3074–3075).
* **Kept** (masqueraded): `rtt: prev.rtt,` and the controller cloned from cellular's path. No outage, so no stale sample.
* **New**: `rtt: RttEstimator::new(config.initial_rtt),` (333 ms) and `congestion.initial_window()` (240 kB, §1). The
  PATH_CHALLENGE's round trip sets smoothed outright (§1 step 8), so after one round trip the pacer runs at 1.25 × 240 kB
  / 40 ms ≈ 60 Mbit/s, above the 20 Mbit/s link, and 240 kB is above Wi-Fi's 100 kB BDP (*derived*). The new branch's extra
  cost over the kept one is at most the first round trip's pacing at 333 ms, under the 3× bound either way: **under
  0.05 s** (*derived*).
* **The frame in flight.** The move goes on with it; the reconnect asks it again whole on a new connection after its
  handshake (§9: 0.23 s against 0.02 s, one frame's time X(F) = 607 232 B × 8 / 20 Mbit/s = 0.24 s, *derived*). Neither
  branch changes that.

**Predictions.** Both cells **shorter**, medians between −0.35 and −0.15 s; the new address's median within 0.05 s of the
control's. Refuted: the new address not *shorter* (the reset costs more than derived), or its median above the control's
by more than 0.05 s.

**The run.** `.github/workflows/move-at-wifi-back.yml` on `claude/reconnect-move-by-case`, one job, one `ubuntu-24.04`
runner: `lab/switch-client/emulated.py`'s namespaces, cell `appears` (on cellular alone, then Wi-Fi added and made the
default, cellular kept 5 s: both paths up), `--ask fill`, §9's series (60 frames of 607 232 B of random bytes, frames
0–55 asked), every link's netem at 20 Mbit/s (`--rate-mbit 20`; 20 ms each way on Wi-Fi, 40 ms on cellular, no loss),
the switch a seeded uniform 0–243 ms after the 8th frame (`--fill-settle-ms 243`) so it lands inside a frame; arms D1
(reconnect) and E-os (move), 8 rounds in seed 20261226's order; first plain (`10.2.0.2` → `10.1.0.2` at the server: the
new branch), then on the same runner with the router masquerading both networks (`10.9.1.1`, a new port: the kept
branch, the control). The server traced (`--trace`); its `migration initiated` lines name the address. Read: each try's
added wait by `trace_read.py waits` (§8's metric), pairs by round, the verdict by `by_case.py`'s `verdict`.

**Void and failed** as §8: a client that ends with a frame missing or not in 120 s failed (an endless wait); a harness
error that stops the job voids it, named, and the job is run once again unchanged. No time here is a phone's; the
times are compared only between arms interleaved on one runner. Not made: a radio, a carrier's NAT, Wi-Fi's own round
trip on a phone, iOS. Bytes for each byte needed are not counted here (§9: at most 1.017× for the reconnect, a floor).

### 4.1 · Results, 2026-12-26 (measured)

Run 51972160170 at `7ece10d9b` (the protocol above pushed at `b276fa45c`, before it), run once as registered. No try void
or failed: 32 of 32 ended with their 56 frames. **Fixtures**: one GitHub `ubuntu-24.04` runner (4 vCPUs, Xeon 6975P-C, the
busiest core at most 7 % in any second: far from saturating), this branch's server and client (sha256 in
`binaries.sha256`), the rig of §4 at 20 Mbit/s, 8 rounds an address, the new address first. Rows:
[`move-after-an-outage/namespaces-wifi-back-51972160170/`](move-after-an-outage/namespaces-wifi-back-51972160170/)
(`new/`, `nat/`: `waits.jsonl`, `trace-read.jsonl` from `trace_read.py moves`, the trace within −0.5 to +1.5 s of each
return; the full trace is left in the run's artifact).

**The server's log names the address**: the 8 moves' `migration initiated` came from `10.1.0.2` plain (a new address,
`PathData::new`) and from `10.9.1.1` with a new port masqueraded (`from_previous`).

| added wait, s | reconnect, median (range) | move, median (range) | move − reconnect, lower median (midpoint), range | verdict, §8's rule |
| --- | --- | --- | --- | --- |
| **control**, masqueraded | 0.290 (0.103–0.300) | 0.063 (0.052–0.145) | −0.215 (−0.215), −0.238 to −0.051; 7 of 8 at −0.1 s or less | **shorter**: §9's sign, so the rig stands for the case |
| **new address** | 0.266 (0.100–0.302) | 0.137 (0.011–0.204) | −0.159 (−0.109), −0.290 to +0.080; 4 of 8 at −0.1 s or less, 4 within | **not decided at this n** (6 of 8 needed) |

**Where the new address's wait goes** (measured, the server's trace from each move's `migration initiated`; 8 moves each):

| | masqueraded | new address |
| --- | --- | --- |
| `new path validated` after the migration | 41.5–42.2 ms (one Wi-Fi round trip) | 41.3–42.1 ms |
| bytes sent in the first 0.1 · 0.2 · 0.3 s | 263 · 418–444 · 848–906 kB (one try: 48 · 87 · 168) | 42–44 · 116–134 · 352–420 kB |
| `blocked by pacing` · `by congestion control` in 0.3 s | 34–162 · 0–9 | 72–90 · 0 |

The link carries 250 kB each 0.1 s. Both branches are held to three times what they received until the PATH_RESPONSE, as
read. After it the kept path sends at once; the new path sends 21 kB, is blocked by pacing, and its next datagrams leave
about 40 ms later: it reaches line rate only between 0.2 and 0.3 s after the migration. The RTT recomputed from the
trace is 41 ms from the PATH_CHALLENGE's ACK on, as read in §1, so the pacer's rate on 240 kB would be above the link;
why quinn's pacer holds the new path back for about 0.2 s is **not derived here**.

**Against the predictions.** The control came out as predicted (shorter, −0.215 s). The new address did not: its median
lies 0.06–0.11 s above the control's (the two medians), past the 0.05 s registered, so the theory that a new address
costs at most the first round trip is **refuted**; the cost is the new path's slow first 0.2 s, measured and not explained.

**Verdict, scoped to this rig.** With a new address at the server, the move is still ahead of the reconnect at Wi-Fi's
return in a fill in 6 of 8 pairs, by 0.11–0.16 s at the median, but the rule does not decide at n = 8 (4 of 8 pairs
at 0.1 s or more). Neither registered outcome holds as written: the gain is neither shown to stand by more than 0.1 s nor
gone. It is smaller than §9's 0.20 s, which was measured on one address. The first version's "reconnect first" never
rested on this gain being absent (`reconnect-after-a-loss.md` §9: at most a quarter of a second an hour); with a new
address that bound is lower, about 1.3 × 0.11–0.16 ≈ 0.14–0.21 s an hour if every return lands in a fill (*derived*).
Nothing the product's reader pays: the product reconnects and does not move, so the new path's slow start is a cost only
of building the move, to be explained then. No phone's time here; a phone's round trip would add a handshake's round
trip to the reconnect (theory, §8).

**For the owner, in plain words.** The one case where moving a connection beat opening a new one was Wi-Fi coming back
in the middle of a download, by 0.2 s. That was measured with the server seeing the same address before and after,
which is not what a phone does. We repeated it with the server seeing a new address, as a phone switching networks
would, and with the old arrangement beside it as a check. The check reproduced the 0.2 s. With a new address, moving
was still ahead in 6 of 8 tries, but only by about 0.1 to 0.16 s, and too unevenly for our rule to call it at eight
tries. The network library starts a moved connection slowly for about a fifth of a second, more than we expected. So
the gain is smaller than first measured, perhaps a fifth of a second an hour at most, and the choice to reconnect first
stands as it was.
