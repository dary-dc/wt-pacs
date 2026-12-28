# An ACK held across an outage, and the server's RTT estimate

Question, 2026-12-26: after an outage that also lost the client's last ACK, the client's first packet acks what the
server sent before the cut, and quinn takes the time since then as an RTT sample (found on the emulator, `both` 5 s:
4.99–5.03 s samples, smoothed 8–35 ms → 631–655 ms, the move +0.50 s against the reconnect;
`claude/reconnect-move-by-case:docs/native/evidence/move-after-an-outage.md` §3). Does dropping that sample remove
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
on each server and patched − unpatched for each arm; the medians and ranges (each median the lower of the middle two, `median_low`: noted 12-27). From each server's trace, the count of
`ACK held past a PTO` lines and `trace_read.py`'s first sample after each return. A try whose cut or start fails is void
and named. Times are compared only between arms interleaved on one runner; nothing here is a phone's time.

## 4 · Results, 2026-12-26 (measured)

Run 51970457378 at `fe17ea915` (the protocol above pushed at `6e45426a6`, before it; `8112b7fb7` after it changed only
how §1 cites the finding's page). Both jobs ran as registered; no try void. Read by `lab/held-ack-rtt/rounds.py read`
(tested) over `by_case.py read`, and `trace_read.py` per round. `trace_read.py` recomputes each sample from the trace's
send and ACK times as the unpatched estimator takes it, so on the patched server its sample is the one the patch
dropped; the `ACK held past a PTO` lines say which were.

**Fixtures.** Two GitHub `ubuntu-24.04` runners with KVM, one a kind; on each, the Android 16 image of
`move-after-an-outage.md` §2 (`emulator.txt` in the rows), the harness's switch client and cutter at `ee26d475a`, the two
servers built on the runner (`binaries.sha256`), BBR, 60 frames of 607 232 B, 20 Mbit/s server to client into a
250 000 B queue for both ports (`shaping.txt`), the fill cycle, 6 rounds. The runner's CPU not sampled; one try at a
time. Rows: [`held-ack-rtt/both-51970457378/`](held-ack-rtt/both-51970457378/) and
[`held-ack-rtt/silent-51970457378/`](held-ack-rtt/silent-51970457378/) (each round's `rows/`, `tries.jsonl`,
`trace-read.jsonl`, the read in `read.jsonl`, each server's held ACKs, migrations, probes and idle timeouts in
`server-*-events.txt`); the full traces are left in the run's artifacts.

**`both`** (12 of 12 tries a server whole):

| | unpatched | patched |
| --- | --- | --- |
| move − reconnect, median (range) ms | +370 (+304 to +988), 6 of 6 above +100 | **−59** (−83 to −35): within 0.1 s, 6 of 6 |
| bytes sent in the move's first 0.5 s after the return | 58–335 kB | 1.28–1.32 MB (the link's 1.25 MB) |
| ACKs dropped as held (reported delay) | — | 8, all 4.99–5.03 s: the outage |

Patched − unpatched by round: the move **−425 ms** median (−1 089 to −359), 6 of 6 shorter; the reconnect −11 ms
(−54 to +45), a tie.

**`silent`** (12 tries a server, none void; 7 of the 24 failed, below):

* In two rounds (1 and 3) Android took Wi-Fi off about 12 s into the drop and the move arm moved to cellular on both
  servers. Its first packet acked what the server sent before the cut, with 11.9–12.9 s of ACK delay. The unpatched
  server took it: its estimate recomputed to 1.5 s, 14.5 kB sent in the next 0.5 s. The patched server dropped it (the
  only 2 held lines of the job, 11.95 and 12.89 s) and sent 1.06–1.29 MB. Patched − unpatched: **−2.77 and −3.81 s**.
* Every other try that finished waited for the drop's end, 20–24 s, on either server: the connection resumed at the
  server's next probe, whose first ACK is fresh, so no stale sample came and the patch had nothing to drop.
* **The 7 failures** (unpatched: 1 reconnect, 1 move; patched: 2 reconnect, 3 move) are one outcome. The server's
  probes, doubling, left no probe between the drop's end (20 s) and the idle timeout (30 s after the last packet). The
  connection closed at 33 s, and the switch client neither re-dialled nor ended. This is a known defect of the switch
  client, with its own fix in flight. No packet reached either server after the drop in those tries, so no ACK could be
  dropped (no held line in their windows). The servers' probe times follow their RTT before the cut, which the patch
  does not touch. So 5 against 2 of 12 is not the patch's (*derived*); these counts alone could not tell either way.

**Each prediction.** `both`: the patched move ties the reconnect and is ~0.4 s shorter than the unpatched move; the
reconnect ties: **holds**. `silent`: where a stale sample came (2 rounds), the unpatched arm was slower: **holds**; where
none came, the arms tie: holds for the tries that finished. Refutation: on `both` the patched move is not longer than its
reconnect; no patched arm is longer than the same unpatched arm at the median on either kind: **not refuted**.

**Verdict, scoped to this rig** (one NAT, so every move is the kept branch; an emulator, not a phone; 6 rounds a kind).
The patch removes the crawl after an outage on a kept path: the half second of `both`, and 3–4 s after a 12 s silence.
It dropped 10 samples, each with a reported ACK delay of the outage's length (4.99–12.89 s): a hold at the client,
not a delay on the path, so none of them was the path's. The case the review is to weigh, a peer whose own hold repeats above a PTO on
every ACK, is not in this rig. The patch is kept.

**For the owner, in plain words.** When a connection comes back after an outage, the phone's first acknowledgement
can be for data sent before the outage. The network library took that as a measure of the network's delay, 5 to
12 seconds, and slowed its sending to a crawl. The fix ignores an acknowledgement the phone itself says it held longer
than the server's retransmission timer. A delay the network adds is still measured, as before. On the emulator, after
both networks dropped for 5 seconds, the moving connection went from half a second slower than a fresh one to as fast.
In the two tries where Wi-Fi went silent until Android gave up on it, it was 3 to 4 seconds faster. A separate fault of
the test client, which already has its own fix, made a third of the silent-Wi-Fi tries fail on both servers alike.
