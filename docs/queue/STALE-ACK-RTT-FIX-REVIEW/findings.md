# STALE-ACK-RTT-FIX-REVIEW: findings (2026-12-26, blind)

Reviewed: `claude/stale-ack-rtt` at `453d084cb` (PR 998, draft into `claude/release-v0`), against the brief, its plan and
`docs/queue-measure-2026-12-22.md` §Reviews. This session wrote none of the work. **No blocker. Ready to merge:
`claude/stale-ack-rtt`, `453d084cb`.**

## 1 · The condition against RFC 9002 (source, read 2026-12-26 from rfc-editor.org/rfc/rfc9002.txt)

* §5.1, lines 326–331: "An endpoint generates an RTT sample on receiving an ACK frame that meets the following two
  conditions: * the largest acknowledged packet number is newly acknowledged, and * at least one of the newly
  acknowledged packets was ack-eliciting." No MUST or SHOULD in that sentence; the section's normative words rule
  samples out ("SHOULD NOT be used", "MUST NOT be generated"), never in.
* §5.3, lines 426–432: "After the handshake is confirmed, any acknowledgment delays reported by the peer that are
  greater than the peer's max_ack_delay are attributed to unintentional but potentially repeating delays, such as
  scheduler latency at the peer or loss of previous acknowledgments. Excess delays could also be due to a noncompliant
  receiver. Therefore, these extra delays are considered effectively part of path delay and incorporated into the RTT
  estimate." Its MUSTs (lines 444–449, the lesser of the delay and max_ack_delay; no subtraction below min_rtt) govern a
  sample that is taken, and the patch leaves them as they were (`cmp::min(peer_max_ack_delay, reported_delay)`).
* §6.2.1, line 629: "PTO = smoothed_rtt + max(4*rttvar, kGranularity) + max_ack_delay".

The patch, read in quinn-proto 0.11.19 with the four patches applied (`scripts/patch_crate.sh quinn-proto`):
`held = space == Data && reported_delay > self.pto(space)`, where `pto(Data)` is `rtt.pto_base() +
ack_frequency.max_ack_delay_for_pto()` (mod.rs 1930–1936), without the PTO backoff, taken before this ACK updates the
estimator. So a held sample is one whose **reported** delay exceeds §6.2.1's PTO: a delay in the network is reported
small and kept. The page's §1 says it is a departure from §5.3's guidance, not from a MUST: **confirmed** (derived from
the quotes). `ack.delay << exponent` is now evaluated for every ACK, not only the Data space's: the same expression as
before, no new panic (a left shift by ≤ 20 in Rust checks the shift amount only).

## 2 · Did it drop a sample that was the path's (the brief's blocker)

**Measured, this rig:** the patched servers logged 10 held lines (`both` 8, 4.99–5.03 s; `silent` 2, 11.95 and
12.89 s; the unpatched servers 0), recounted from `server-*-events.txt`. Each equals its outage's length: a hold at the
client, not path. **None was the path's.** No blocker.

**Derived, not measured (D1):** §5.3's own case, a peer's scheduler latency, is dropped only above a whole PTO, i.e.
≥ 25 ms + srtt + max(4·rttvar, 1 ms) of hold between the peer processing a packet and sending its ACK (≈ 28 ms on a
1 ms LAN; ≈ 60–150 ms on a 20–50 ms phone path). quinn reports `now − received` from its own processing time, so time a
packet waits in the peer's socket is in the sample and never in the reported delay. A one-off stall: the unpatched
estimator would move srtt by ⅛ of (stall − 25 ms); dropping it costs nothing measurable. A stall that repeats on every
ACK: srtt stays at the path's and the PTO fires before each held ACK, a spurious probe per hold; a PTO cuts no window
(RFC 9002 §6.2) and the held ACK still acks everything, so no spurious loss. That costs probe bytes, not a crawl.
No row here has a real peer's reported ACK delays (the phone sittings record srtt and `rtt_latest_us`, not the delay).
Nothing to do now: the case is not shown on any peer. The cheapest check, when a phone sitting next runs with the
server's quinn trace: count `ACK held past a PTO` lines outside an outage; any is D1 seen.

## 3 · The protocol and the run

* Protocol (§3) pushed at `6e45426a6`, 2026-12-26 15:45:18 UTC (the repository's push activity); run 51970457378 created
  15:47:20 at `fe17ea915`, the only run of `held-ack-rtt.yml` on the branch. `6e45426a6..fe17ea915` changes no doc (the
  workflow, `rounds.py`, its test, a comment). **Pushed before the first counted try: confirmed.**
* Server order per round recomputed from `random.Random(20261226 + round)`: matches `rounds.jsonl` on both kinds.
* `both` from `read.jsonl`: unpatched move − reconnect 304…988, patched −83…−35 (6 of 6 within 0.1 s); move
  patched − unpatched −1 089…−359 (6 of 6 shorter); reconnect −54…+45. Recomputed exactly. `silent`: 7 failures
  (unpatched 1+1, patched 2+3) and the two moved rounds −2 767 and −3 809 ms, recomputed. The failures' probes,
  doubling from the pre-cut RTT, with no held line in their windows: consistent with "not the patch's".
* The claim stays inside the fixtures (one NAT, emulator, 6 rounds a kind) in §4, `design.md`'s row and the Result.

## 4 · Code: claims rerun, mutants redone (this container, `cargo test`, debug)

| patch | held ACK test | late ACK test |
| --- | --- | --- |
| as written | passes (6 of 6 runs) | passes (6 of 6) |
| condition removed (`held = false`) | **fails** | passes |
| every Data sample dropped | passes | **fails** |
| `<` for `>` | **fails** (4 of 4) | **fails** 3 of 4, passed once |
| threshold `peer_max_ack_delay` for the PTO (this review's) | passes | passes: **survives** |

Server tests: 196 passed, 4 ignored. CI's gate at `453d084cb` (run 51975251515): success. Line docs at the release tip
merged (a fast-forward): `transport.md` 12 288 B, exactly the limit. Outside the brief: nothing (server.rs only below
`mod tests {`, the patch and its two build hooks, the workflow on the branch only, `permissions` read, actions pinned).
Simpler form: one condition is the simplest; `&& !held` would drop the trace line the run reads.

## Minors (none blocks; for the gathering row)

* **m1** (test gap): no test holds that a peer hold between max_ack_delay and the PTO is still sampled, so the
  threshold could narrow to `peer_max_ack_delay` (§5.3's scheduler case dropped) with the gate green. A client that
  holds its own ACK cannot be made on loopback with quinn's client as it is; say so in §2 of the page, or test it at
  quinn-proto's level.
* **m2** (wording): `rounds.py`'s "median" of 6 is the lower one (`sorted[(n−1)//2]`); the page should say so. The
  midpoints: +371, −53, −413.5, +0.5 ms; no conclusion moves.
* **m3** (wording): `scripts/patch_crate.sh`'s header lists port-only-change, ask-behind-fill-headers, held-ack-rtt "in
  the order of WHAT's last three", which are requeue-on-priority, port-only-mapped, held-ack-no-rtt.
* **m4**: the late-ACK test passed once in four under the `<` mutant; a weak witness for that mutant, stable on the code.
