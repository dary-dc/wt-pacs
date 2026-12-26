# An ACK held across an outage, and the server's RTT estimate

Question, 2026-12-26: after an outage that also lost the client's last ACK, the client's first packet acks what the
server sent before the cut, and quinn takes the time since then as an RTT sample (found on the emulator, `both` 5 s:
4.99–5.03 s samples, smoothed 8–35 ms → 631–655 ms, the move +0.50 s against the reconnect; on
`claude/reconnect-move-by-case`, `docs/native/evidence/move-after-an-outage.md` §3). Does dropping that sample remove
the wait, and does it drop any sample that was the path's?

**The decision.** Whether the quinn-proto patch `patches/quinn-proto-0.11.19-held-ack-no-rtt.patch` is kept in the
server. Kept if the run below shows the move's wait after an outage gone on a kept path and no sample the patch drops is
the path's; dropped (and the fix falls back to resetting the estimator in `from_previous` alone) if it removes nothing
or drops a sample that was the path's.

## 1 · Theory from the sources

Sources, read 2026-12-26 by the session that wrote the patch: RFC 9002 from rfc-editor.org; quinn-proto 0.11.19 with
this repository's patches applied by `scripts/patch_crate.sh quinn-proto`.

* RFC 9002 §5.1, *read*: "An endpoint generates an RTT sample on receiving an ACK frame that meets the following two
  conditions: the largest acknowledged packet number is newly acknowledged, and at least one of the newly acknowledged
  packets was ack-eliciting." The sample is "latest_rtt = ack_time - send_time_of_largest_acked".
* RFC 9002 §5.3, *read*: "After the handshake is confirmed, any acknowledgment delays reported by the peer that are
  greater than the peer's max_ack_delay are attributed to unintentional but potentially repeating delays, such as
  scheduler latency at the peer or loss of previous acknowledgments. [...] Therefore, these extra delays are considered
  effectively part of path delay and incorporated into the RTT estimate." and the endpoint "MUST use the lesser of the
  acknowledgment delay and the peer's max_ack_delay after the handshake is confirmed".
* quinn-proto, *read*: the peer reports `ack_delay` as the time since it received the largest packet it acks
  (`spaces.rs` 690–692, `now - received`); the sample is taken whole with the delay capped (`mod.rs` 1538–1548, before this patch).

**The patch** (one condition in `on_ack_received`): no RTT sample when the ACK delay the peer reports exceeds the
current PTO, in the Data space. The PTO already holds the peer's `max_ack_delay` (`pto()`: `pto_base() +
max_ack_delay`), so a delay a compliant peer takes on purpose never reaches it (*derived*); what passes it is a hold of
more than the path's smoothed RTT + 4·rttvar beyond that, which RFC 9002 §5.3 calls "scheduler latency at the peer or
loss of previous acknowledgments".

**Against RFC 9002** (*derived*): the MUST of §5.3 is about how much delay to subtract from a sample that is taken; it
holds unchanged. The patch departs from §5.3's guidance that excess delays are "effectively part of path delay": for a
delay above a PTO it takes no sample at all. §5.1 states when a sample is generated, not that every such ACK must give
one (its own SHOULD NOT and MUST NOT rule samples out). Before the handshake is confirmed §5.3 would use a large delay
uncapped; quinn caps it always, and the patch drops a Data-space sample whose delay exceeds the PTO then too, which
errs on the same side.

**What a dropped sample could have been** (*derived*): one whose reported delay is the peer's own hold — its ACK lost
and sent again later, or its process descheduled. The time between the peer's receipt and its ACK is not on the network
in either case. A sample the network itself delays (a queue, a long path) is reported with a small delay and is kept.
The refuting case is a peer whose hold repeats on every ACK (a phone's scheduler stalling above a PTO each time): there
the estimate would stay low and the PTO would fire early. Not measured here; the second unit test below holds only
that a delay in the network is still taken.

**Predictions.** `both` (both networks down 5 s, the move a port-only change through the emulator's one NAT, the
kept branch): the patched server's move ties the reconnect within 0.1 s at the median and is shorter than the
unpatched server's move by about §3's 0.50 s; the reconnect's wait is the same on both servers within 0.1 s. `silent`
(Wi-Fi silent 20 s, no notice: by `reconnect-after-a-loss.md` §9 each arm mostly keeps its connection through the
drop, the surviving-connection case): a stale sample comes only when the client's first packet after the return
precedes the server's next probe, with an RTT of up to 20 s; where it comes, the unpatched arm is slower than the
patched one; where it does not, they tie within 0.1 s. In the patched server's trace, an `ACK held past a PTO: no RTT
sample` line at each return where the unpatched one shows a stale sample. **Refuted** if, on `both`, the patched move
is longer than the patched reconnect by 0.1 s or more at the median, or on either kind a patched arm is longer than the
same unpatched arm by 0.1 s or more at the median.

## 2 · The unit tests (measured, loopback)

`server/src/transport/server.rs`: `an_ack_held_across_an_outage_leaves_the_rtt_estimate_alone` (the server's socket
drops what it receives for 50 ms, then both directions for 2 s; the client moves to a new port; the highest smoothed
RTT in the next 300 ms must stay under 100 ms) and `acks_late_in_the_network_raise_the_rtt_estimate` (the server's
socket holds the client's ACKs 300 ms; the highest smoothed RTT after must exceed 50 ms). Fixture: one container,
loopback, a raw QUIC server with the default controller filling a stream to a quinn client.

| patch | held ACK: highest smoothed RTT | late ACKs: highest smoothed RTT |
| --- | --- | --- |
| as written | 1.7 ms: passes | 79 ms: passes |
| condition removed (the unpatched estimator) | 219 ms: **fails** | 79 ms: passes |
| every Data-space sample dropped | 1.4 ms: passes | 1.3 ms: **fails** |
| `<` for `>` | 251 ms: **fails** | 1.5 ms: **fails** |

## 3 · The run (pre-registered here, before any counted try)

One workflow, `.github/workflows/held-ack-rtt.yml` on `claude/stale-ack-rtt`, a job per kind, `both` and `silent`, run
once. Each job: one GitHub `ubuntu-24.04` runner with KVM, the Android image, the switch client, the cutter, the
shaping and `by_case.py` of `move-after-an-outage.md` §2's emulator job (from `claude/reconnect-move-by-case` at
`ee26d475a`), the fill cycle, arms reconnect and move. Two `series-server --raw-quic` on the runner's loopback, both
traced (`quinn_proto::connection=trace`), both shaped to 20 Mbit/s server to client: **unpatched** at `claude/release-v0`
`2c2fc1849` on port 4434, **patched** at this branch's commit on port 4435, the same 60 frames of 607 232 B. 6 rounds;
in each, the order of the two servers from `random.Random(20261226 + round)`, and within each server the order of the
two arms by `by_case.py`'s own seed, so each round holds four tries.

Read: each try's added wait as `reconnect-after-a-loss.md` §8's metric (`by_case.py read`); per round, move − reconnect
on each server and patched − unpatched for each arm; the medians and ranges. From each server's trace, the count of
`ACK held past a PTO` lines and `trace_read.py`'s first sample after each return. A try whose cut or start fails is void
and named. Times are compared only between arms interleaved on one runner; nothing here is a phone's time.
