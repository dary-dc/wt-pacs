# What do the three server changes for 0-RTT cost, and what does each earn alone?

The three changes [`reconnect-0rtt.md`](reconnect-0rtt.md) §(d) designed, built on `claude/zero-rtt-server-cost`
(from `claude/release-v0` at `2b7610d05`), each its own commit, aimed at the native ALPN (`wt-pacs/1`). (*Corrected
2026-12-25, after the blind review*: this said "on the native ALPN only: WebTransport and the WebSocket unchanged".
Changes 1 and 3 reach every ALPN of the one QUIC endpoint, WebTransport's included; only change 2 is the native ALPN's
alone. The WebSocket, over TCP, is unchanged. §Verdict says why that is safe and what it may give a browser.) Protocol written and pushed 2026-12-25 by the session that built the changes, before the
first counted run (the row's rule; no separate pre-registering session, a limit named below).

## The decision

**Whether the server takes 0-RTT with the first native version, later, or never.** It rests on the changes' real
size, their risk, and what each earns alone. Outcomes and where each leads:

* **Each change earns what §(a) predicts, and the three are small and bounded:** the server side is cheap to take
  whenever the native client is; what is left to decide is the client's half and how often a reader opens on an
  address it used before (not measured anywhere: §Open below).
* **Address tokens alone earn the round trip on a crowded server, early data adding nothing there:** take the tokens
  alone first, the early data later or never.
* **A change earns nothing alone, or costs more than predicted (a dependency, a memory bound, a replay unbounded):**
  that change is left out and the page says why.

## Predictions (*theory*, from §(a) and the sources quoted there)

`R` is the relay's round trip. A dial starts at 0; the ask leaves with the client's first 1-RTT flight (1 `R`)
without early data, with its first flight (0) with it. quinn's BBR starts at a window of 240 000 B
(`K_MAX_INITIAL_CONGESTION_WINDOW * BASE_DATAGRAM_SIZE`, `congestion/bbr/mod.rs:534`); before an address is proved the
server sends at most `3×` what it received and one datagram more (`connection/mod.rs:590–598`, the test
`an_ask_in_early_data_is_answered_before_the_handshake_completes`): about 3.6–5 kB against a 1 200 B first flight.
The frames: 2 000 B (fits that budget), 12 000 B (does not), 262 144 B (over the start window). First byte / last
byte of the frame, in `R`:

| arm (server build) | new reader | used before: 2 000 / 12 000 / 262 144 B | crowded, used before: 2 000 / 12 000 / 262 144 B |
| --- | --- | --- | --- |
| `base` (none) | 2 / 2, 2, 3 | 2 / 2, 2, 3 | 3 / 3, 3, 4 (a Retry) |
| `tickets` (1) | as `base` | as `base`: the 0-RTT ask is read at the handshake's end | as `base` |
| `early` (1+2) | as `base` | 1 / **1**, 2, 3 | 2 / 2, 2, 3: the Retry proves the address, the retried 0-RTT ask is answered uncapped |
| `all` (1+2+3) | as `base` | 1 / **1, 1, 2** | 1 / 1, 1, 2: the token spares the Retry |
| `tokens` (3 alone) | as `base` | as `base`: no early data | 2 / 2, 2, 3: the token spares the Retry |

**Refuted if** a cell's median sits half an `R` or more from its prediction, or if `tickets` differs from `base`
anywhere, or `tokens` from `base` outside the crowded column. A new reader is the control: every arm must read
2 / 2, 2, 3 there.

## Protocol

* **Arms:** five server builds, one per row above, from commits `2b7610d05` (`base`), `1671b667d` (`tickets`),
  `f3f2ae70f` (`early`), the branch head (`all`), and `base` with the third commit's `server/Cargo.toml` (`tokens`).
* **Client:** `lab/window-harness`'s `zero_rtt`, the client's half of §(d) item 4: one `quinn::ClientConfig` per reader
  kept across its dials (rustls's ticket store, quinn's token store), `enable_early_data`, the ask written before
  the handshake when `into_0rtt` succeeds, sent again if the early data is rejected. *new*: a fresh reader's one dial.
  *used*: one completed dial reading the frame whole, closed, then the counted dial. *crowded*: as *used*, with 8
  sessions held from the same address before the counted dial (half the per-address bound of 16,
  `transport/admission.rs`).
* **Link:** `lab/scripts/link_impair.py`, 50 ms each way (`R` = 100 ms), no rate limit, no loss, a queue it never
  fills; loopback underneath.
* **Order:** `lab/scripts/zero_rtt_cells.sh`: 5 rounds; each round every arm in a seeded order on a fresh server
  process, each arm's nine cells (three cells × three frames) in a seeded order. Seed 20261225.
* **Read:** each row's first and last byte in `R`; the median of 5 per arm × cell × frame, with min and max.
* **Counted, not timed as a phone.** A cloud container and a userspace relay: a count of round trips is what the cell
  reads; no millisecond here is a reader's wait.

## The three changes

| change | commit | product lines | dependencies | memory |
| --- | --- | --- | --- | --- |
| 1. tickets offer 0-RTT: `tls.max_early_data_size = u32::MAX` in `build_endpoint` | `1671b667d` | 1 and a comment | none | none new: resumption is stateful already, rustls's default store of 256 sessions, two a connection (*source*, `rustls/src/server/builder.rs:113`, `:123`) |
| 2. `into_0rtt()` on `wt-pacs/1`; before the handshake completes only `request_frame` and `stream_frames` are taken, any other message ends the session | `f3f2ae70f`, and `769bfee3a` (below) | 27 added, 6 removed, 6 of them comments | none (`futures-util`, already one) | none a client beyond today's session; a replay's, below |
| 3. address tokens: quinn-proto's `bloom` feature | `7fe0b3833`, `Cargo.lock` at `5d666e138` | one feature and a comment | `fastbloom` 0.17.0 and `siphasher` 1.0.6, both MIT or Apache-2.0; `fastbloom` has no `unsafe`, `siphasher` 12 `unsafe` lines (read, 2026-12-25). *Corrected 2026-12-25:* five, not two: `fastbloom` brings `foldhash` 0.2.0 (Zlib), `libm` 0.2.16 (MIT) and `portable-atomic` 1.15.0 (MIT or Apache-2.0) into the shipped server (`cargo tree -i`), lines naming `unsafe` 13, 61 and 808 (grep, not read); `deploy/THIRD_PARTY_NOTICES` 169 crates to 174 | 8 B a token used while the log is a hash set, bounded at 10 MiB for the whole server, then fixed (`bloom_token_log.rs:252`, *source*); two tokens of about 60 B sent a connection (*not measured*) |

**What fails if a change is wrong, found while building it:** with change 2 the server may close a raw session before its handshake completes, and such a close reaches the client as `APPLICATION_ERROR` with its code and reason dropped (RFC 9000 §10.2.3); the existing test `under_root_a_raw_session_is_refused_as_a_bad_series_name` failed on it, and the refusal now waits for the handshake (`769bfee3a`, after the counted run, on a path it did not take: the run served `--series`). A reader whose early data is rejected (its ticket gone with a restart, another server process, or the store's 256 places full) falls back to a full handshake and asks again: no gain, no loss.

Tests, each mutated (the change taken out, the test seen to fail, 2026-12-25), all in `server.rs`:

| test | claim | mutation | failed |
| --- | --- | --- | --- |
| `a_second_native_dial_has_its_early_data_accepted` | a reader's second dial sends its ask in 0-RTT and the server accepts it | change 1 removed | yes: no 0-RTT keys |
| `an_ask_in_early_data_is_answered_before_the_handshake_completes` | behind a relay that lets no handshake finish, the frame's head arrives, and the server sends at most `3×` + one datagram | change 2 removed (`connecting.await`) | yes: no answer in 3 s |
| `only_a_read_is_taken_from_early_data` | `end_stream` then an ask: a frame after the handshake, none in 0-RTT | the refusal removed | yes: a frame came |
| `a_non_read_after_a_read_in_early_data_ends_the_session` | an ask, `end_stream`, an ask, all in 0-RTT behind that relay, with a token: one frame at most | the refusal removed; only the first early message gated | yes: two frames, both times |
| `an_address_token_lifts_the_cap_on_an_early_answer` | a reader holding a token gets the whole 64 kB frame before the handshake completes | change 3 removed | yes: no whole frame |
| `an_address_token_spares_a_crowded_servers_retry` | past half the per-address bound, a dial with a token meets no Retry, one without does | change 3 removed | yes: a Retry |

Redone 2026-12-25 after `claude/release-v0`'s merge (`303c645f0`), on `9694bb2db`: each mutation fails the tests named
for it, change 1's four more, change 2's also the token test; unmutated, the six pass.

## Results, 2026-12-25 (*measured*: counts of round trips)

Run by the building session, `lab/scripts/zero_rtt_cells.sh <arms> <out> 5 100`, after the protocol's push
(`d75905378`); before it, one uncounted pilot of `all` alone, to see the harness work. 225 rows, none failed:
[`zero-rtt-server-cost/rows.jsonl`](zero-rtt-server-cost/rows.jsonl); the table is
`lab/scripts/zero_rtt_summary.py` on them. Round trips to the frame's first / last byte, median of 5 (min–max); the
envelope is the frame and 4 B:

| arm | cell | 2004 B: first / last | 12004 B: first / last | 262148 B: first / last | early data sent, accepted |
| --- | --- | --- | --- | --- | --- |
| `base` | new | 2.04 (2.04–2.04) / 2.04 (2.04–2.04) | 2.04 (2.04–2.05) / 2.04 (2.04–2.05) | 2.04 (2.04–2.04) / 4.27 (4.05–4.38) | 0, 0 of 15 |
| `base` | used | 2.03 (2.03–2.04) / 2.03 (2.03–2.04) | 2.03 (2.03–2.04) / 2.03 (2.03–2.04) | 2.03 (2.03–2.04) / 4.27 (4.01–4.97) | 0, 0 of 15 |
| `base` | crowded | 3.03 (3.03–3.04) / 3.03 (3.03–3.04) | 3.04 (3.03–3.05) / 3.04 (3.03–3.05) | 3.04 (3.04–3.04) / 5.05 (5.02–5.97) | 0, 0 of 15 |
| `tickets` | new | 2.04 (2.04–2.05) / 2.04 (2.04–2.05) | 2.04 (2.03–2.04) / 2.04 (2.03–2.04) | 2.04 (2.04–2.04) / 4.26 (4.02–4.92) | 0, 0 of 15 |
| `tickets` | used | 2.03 (2.03–2.05) / 2.03 (2.03–2.05) | 2.03 (2.03–2.04) / 2.03 (2.03–2.04) | 2.04 (2.03–2.04) / 4.03 (3.99–4.41) | 15, 15 of 15 |
| `tickets` | crowded | 3.04 (3.03–3.04) / 3.04 (3.03–3.04) | 3.04 (3.03–3.04) / 3.04 (3.03–3.04) | 3.04 (3.04–3.04) / 5.04 (5.02–5.36) | 15, 15 of 15 |
| `early` | new | 2.04 (2.04–2.04) / 2.04 (2.04–2.04) | 2.04 (2.04–2.04) / 2.04 (2.04–2.04) | 2.04 (2.04–2.05) / 4.04 (3.98–4.28) | 0, 0 of 15 |
| `early` | used | 1.02 (1.02–1.03) / 1.02 (1.02–1.03) | 1.02 (1.02–1.02) / 2.03 (2.03–2.03) | 1.02 (1.02–1.02) / 4.95 (4.28–7.78) | 15, 15 of 15 |
| `early` | crowded | 2.03 (2.03–2.03) / 2.03 (2.03–2.03) | 2.03 (2.02–2.03) / 2.17 (2.17–2.17) | 2.03 (2.02–2.03) / 5.26 (4.80–5.57) | 15, 15 of 15 |
| `all` | new | 2.04 (2.04–2.04) / 2.04 (2.04–2.04) | 2.04 (2.04–2.04) / 2.04 (2.04–2.04) | 2.04 (2.04–2.05) / 4.40 (4.04–4.97) | 0, 0 of 15 |
| `all` | used | 1.02 (1.02–1.02) / 1.02 (1.02–1.02) | 1.02 (1.02–1.02) / 1.15 (1.15–1.16) | 1.02 (1.02–1.02) / 3.82 (2.85–4.21) | 15, 15 of 15 |
| `all` | crowded | 1.02 (1.02–1.02) / 1.02 (1.02–1.02) | 1.02 (1.02–1.02) / 1.16 (1.15–1.16) | 1.02 (1.02–1.02) / 4.42 (3.80–4.53) | 15, 15 of 15 |
| `tokens` | new | 2.04 (2.04–2.05) / 2.04 (2.04–2.05) | 2.04 (2.04–2.04) / 2.04 (2.04–2.04) | 2.04 (2.04–2.05) / 4.05 (4.03–4.05) | 0, 0 of 15 |
| `tokens` | used | 2.03 (2.03–2.04) / 2.03 (2.03–2.04) | 2.03 (2.03–2.03) / 2.03 (2.03–2.03) | 2.03 (2.03–2.04) / 4.34 (4.00–4.92) | 0, 0 of 15 |
| `tokens` | crowded | 2.03 (2.03–2.03) / 2.03 (2.03–2.03) | 2.03 (2.03–2.03) / 2.03 (2.03–2.03) | 2.03 (2.03–2.03) / 4.04 (3.96–4.22) | 0, 0 of 15 |


**Against the predictions.** Every first byte, and every last byte of the 2 000 B and 12 000 B frames, sits within
0.17 `R` of its prediction: the control (*new*) reads 2 in every arm, `tickets` reads as `base` everywhere, `tokens`
as `base` but for the crowded column, and the crowded `early` arm gets its frame uncapped after the Retry, as
predicted. **Missed:** the 262 144 B frame's last byte. Predicted 3 (`base`) and 2 (`all`), it read 4.0–4.4 for a new
reader in every arm and 3.8 for `all` used before; the start window is not what binds it here, and what does was not
read (pacing and the relay's timing are the candidates, neither checked). With early data but no token (`early`) its
median rose to 4.95 used before and 5.26 crowded, against `base`'s 4.27 and 5.05, with a spread to 7.78: a frame
larger than the unvalidated budget may lose more than it gains from 0.5-RTT data. Cause not read; the cell is 5 rows.

**What each change earns alone** (*measured* above, on this relay):

* **Tickets offering early data (1):** nothing. The ask rides 0-RTT (15 of 15 accepted) and is read when the
  handshake ends, so the answer leaves when it would have.
* **Reading early data at once (2, needs 1):** one `R` to the first byte for a reader who dialled before, crowded or
  not; the whole frame one `R` sooner only when it fits the unvalidated budget (2 000 B: 2.03 → 1.02; 12 000 B: no
  gain uncrowded, 2.03 for both).
* **Address tokens alone (3):** one `R` on a crowded server, to every byte of every frame (3.04 → 2.03); nothing
  uncrowded.
* **All three:** first byte at 1.02 for a reader who dialled before, crowded or not; the 12 000 B frame whole at
  1.15 against 2.03 (uncrowded) and 3.04 (crowded); the 262 144 B frame about half an `R` sooner (3.82 against 4.27;
  4.42 against 5.05).

## Why the early 262 144 B cell is slower: protocol, 2026-12-25 (pushed before its first run)

Written by the session that finishes the branch (not its builder), before any of the runs below.

**The decision.** Whether the `early` arm's large-frame cell (§Results: last byte 4.95 `R` used before against `base`'s
4.27; a returning reader whose address changed holds a ticket and no valid token) is a cost of ours to fix before
0-RTT is taken, or a bound to name. Outcomes: *ours* (our server's choice or our patch of quinn makes it): fix it, rerun
this protocol on the fix; *the dependency's, outside our choices*: name the bound on this page and in the Verdict; *not
reproduced* (the medians within 0.5 `R` over 10 rows each): say the 5-row reading was the spread, and close the owed cell.

**Candidates (*theory*, from the sources):**

* **C1, the congestion controller reads the amplification-limited flight as the path's rate.** Before the address is
  proved the server sends at most `3×` what it received (`connection/mod.rs:590–598`); a send loop stopped there is
  not marked application-limited (`self.app_limited = buf.is_empty() && !congestion_blocked`, `:947`), so BBR's
  bandwidth samples from the 0.5-RTT flight count, and its startup ends after three rounds without 25% growth
  (`check_if_full_bw_reached`, `congestion/bbr/mod.rs:372–392`). *Predicts:* `early` slower than `base` under BBR,
  no slower under Cubic; no loss.
* **C2, a loss or a probe timeout.** *Predicts:* `lost` or `congestion_events` above 0 in the server's session line
  of the slow rows, under either controller.
* **C3, neither: the relay's timing or the five rows' spread.** *Predicts:* `early` within 0.5 `R` of `base` under
  both controllers, or as slow under both with no loss.

**Arms:** four, two server builds by two controllers, interleaved: `base` (`claude/release-v0` at `851d5130c`, no
0-RTT change) and `early` (this branch after the release's merge, `303c645f0`, with `server/Cargo.toml`'s `bloom`
feature taken out: tickets and early data, no tokens), each with the default `--congestion bbr` and with
`--congestion cubic`. **Cell:** *used* only, the 262 144 B frame (frame 2). **Order:** `lab/scripts/zero_rtt_cells.sh`
as in §Protocol, 10 rounds, seed 20261225, `CELLS=used:2`, the server's log kept per round and arm (`LOGS=1`); the
same relay at 100 ms. **Read:** the median and range of the last byte in `R` per arm; each row's server
`session path` line (`cwnd`, `lost`, `congestion_events`, `sent`). Then, uncounted, one row per BBR arm with
`RUST_LOG=quinn_proto=trace` on the server, to read the send timeline the counted rows point to.
**Limits:** the cloud container and the userspace relay of §Protocol; a count of round trips, not a phone's time.

### Results, 2026-12-25 (*measured*: counts of round trips; the reading of the traces *source* and *uncounted*)

Run by the same session after the protocol's push (`2f25a87b7`), `CELLS=used:2 LOGS=1 lab/scripts/zero_rtt_cells.sh
<arms> <out> 10 100`, the Cubic arms a wrapper adding `--congestion cubic`. 40 rows, none failed:
[`zero-rtt-server-cost/cause/`](zero-rtt-server-cost/cause/rows.jsonl) (rows and each round's server log); the table is
`lab/scripts/zero_rtt_summary.py` on them. Round trips to the 262 148 B envelope's first / last byte, median of 10:

| arm | first / last | early data sent, accepted | server's counted dial: lost, congestion events |
| --- | --- | --- | --- |
| `base` | 2.03 (2.03–2.04) / 4.05 (3.96–4.37) | 0, 0 of 10 | 0, 0 |
| `early` | 1.02 (1.02–1.03) / **4.70 (4.26–7.92)** | 10, 10 of 10 | 0, 0 |
| `base-cubic` | 2.03 (2.03–2.04) / 6.67 (6.66–6.69) | 0, 0 of 10 | 0, 0 |
| `early-cubic` | 1.02 (1.02–1.02) / 6.60 (6.42–6.62) | 10, 10 of 10 | 0, 0 |

**Against the candidates.** Reproduced: under BBR `early`'s last byte is 0.65 `R` later than `base`'s, with no loss
(C2 refuted, C3 refuted); under Cubic no later (−0.07 `R`). C1's predictions hold; its mechanism, as written, does not
(below). `base`: 7 of 10 rows at 3.96–4.05, 3 at 4.26–4.37. `early`: none at or under 4.05, 5 at 4.26–4.45, 3 at
4.96–4.97, 2 at 7.78–7.92 (those two sent 198 packets at a 1 452 B MTU where the others sent 230 at 1 420 B).

**What the traces show** (uncounted: one round of each BBR arm with `RUST_LOG=quinn_proto=trace`, then rounds with a
scratch build that logs BBR's state at each ACK, [`cause/bbr/instrumentation.diff`](zero-rtt-server-cost/cause/bbr/instrumentation.diff),
its lines in [`cause/bbr/`](zero-rtt-server-cost/cause/bbr/diag-server-1-early.txt); neither build is the product):

* In both arms the frame's bulk leaves when the handshake completes (1 `R`), about 236 kB under the 240 000 B start
  window; the early flight before it is the amplification budget's 2 342 B. What differs is the tail past the window.
* quinn 0.11.19's BBR enters ProbeRtt at its first ACK not marked application-limited, because its min-RTT clock
  has never started (`is_min_rtt_expired`, `congestion/bbr/mod.rs:213–219`, `.unwrap_or(true)`), and there its window
  is `0.75 ×` bandwidth estimate `×` min RTT (`get_probe_rtt_cwnd`, `:276–282`, `PROBE_RTT_BASED_ON_BDP = true`,
  `:650`). Its bandwidth estimate is the lower of the last two sends' and the last two ACKs' rates
  (`bw_estimation.rs:64`). Every instrumented row of both arms (20) showed `mode=ProbeRtt` from the first such ACK on.
* So whether the tail leaves in the first ACKs' round depends on that estimate at that moment: 2.29 MB/s in a `base`
  row (a window of 172 kB, the tail gone at once), 0.29 MB/s in an `early` row (22 kB: the last 26 kB over two more
  round trips, 4.97). A `base` row of the instrumented build read 4.99 the same way: the cap is not early data's, but
  it binds `early` more often. Why the early arm's estimate runs lower in that round (its bulk's first ACK starts BBR's
  second round, `base`'s its first) was not read.
* The 7.8 rows: the early flight's own ACK, at 1 `R`, was the first not marked application-limited (the server's last
  send had stopped at the amplification limit with data left, which quinn does not count as application-limited:
  `self.app_limited = buf.is_empty() && !congestion_blocked`, `connection/mod.rs:947`), so ProbeRtt's window was set
  from that 2.3 kB flight's rate (178 kB/s, 13 kB): the bulk itself left at 13 to 19 kB a round trip.
* A pilot (5 rounds, uncounted) of a scratch patch counting the amplification limit as application-limited left the
  4.96 rows as they were (3 of 5 against 1 of 5 unpatched), as the reading predicts: it reaches only the 7.8 rows.

**Verdict** (scope: this relay, no loss, one 262 144 B frame, quinn 0.11.19's BBR): the slower large frame is the
server's congestion controller, not the 0-RTT changes: its ProbeRtt at the connection's start caps a frame's tail
past the 240 kB start window at `0.75 ×` a crude bandwidth estimate, in both arms, and early data makes the low
estimate likelier. **The bound:** frames that fit the start window are untouched (the 2 000 and 12 000 B frames above);
past it the tail costs up to about 1 `R` (4.96 against 4.05), 2 rows of 10 up to about 4 `R`; the first byte comes
1 `R` sooner. The fix is the controller's, for every connection, `base` included: PR 785's `bbr-clock-at-start`, the owner's to
take. On it this cell reads 3.08 `R` with early data and 3.10 without, against 4.04 unpatched (§On the clock patch).

### On the clock patch, protocol 2026-12-25 (pushed before its run)

The ProbeRtt at a connection's start is what `claude/bbr-start-for-release`'s `bbr-clock-at-start` patch (draft PR 785,
at `6cf1d9535`, [`bbr-clock-at-start.md`](https://github.com/dary-dc/wt-pacs/blob/6cf1d9535/docs/transport/evidence/bbr-clock-at-start.md)
there) removes; its adoption is the owner's, pending. **The decision it feeds:** whether that patch also removes this
cell's cost, so the 0-RTT verdict can say so. **Arms:** `base`, `early` as above and each merged with that branch
(`base-clock`, `early-clock`), BBR. **Cell, order, read:** as the protocol above, 10 rounds, seed 20261225, `CELLS=used:2`.
**Predicted (*theory*, from the reading above):** both clock arms at about 4.0 `R` with no row over 4.5; `early-clock`
not later than `base-clock`, its first byte at 1 `R`. **Refuted if** `early-clock`'s median is 0.5 `R` or more above
`base-clock`'s, or either clock arm's above its unpatched arm's.

### On the clock patch, results 2026-12-25 (*measured*: counts of round trips)

Run after that protocol's push (`3e57a167f`); the clock arms are scratch merges of `6cf1d9535` onto each arm's commit
(`scripts/patch_crate.sh`'s patch list the union of both sides; nothing else conflicting builds). 40 rows, none failed:
[`zero-rtt-server-cost/clock/`](zero-rtt-server-cost/clock/rows.jsonl), `lab/scripts/zero_rtt_summary.py` on them:

| arm | first / last |
| --- | --- |
| `base` | 2.03 (2.02–2.03) / 4.04 (4.01–4.95) |
| `early` | 1.02 (1.01–1.02) / 4.38 (4.34–4.94) |
| `base-clock` | 2.03 (2.02–2.03) / **3.10 (3.07–3.14)** |
| `early-clock` | 1.02 (1.01–1.02) / **3.08 (3.08–3.09)** |

**Against the predictions.** Not refuted: `early-clock` is not later than `base-clock`, neither clock arm above its
unpatched arm, no row over 4.5. The value was missed, the good way: 3.1, not 4.0. That is §Predictions' first
figure for `base` (3), which §Results had missed at 4.0–4.4: the cap read above is that miss's cause too. Early
data's last-byte gain over the patched `base` is nothing here (the frame is past the start window either way); its
first byte stays 1 `R` sooner.

## Replay: what a replayed first flight costs the server

* **What may arrive in early data:** `request_frame` and `stream_frames`, both reads. Any other message read before
  the handshake completes ends the session (`only_a_read`, tests `only_a_read_is_taken_from_early_data` and
  `a_non_read_after_a_read_in_early_data_ends_the_session`); the stream's end is a goodbye, as after the handshake.
  The gate lifts only when the handshake has completed. quinn's handshake future gives whether 0-RTT was accepted,
  `x.send(self.inner.accepted_0rtt())` on `Connected`, and also `false` when the connection ends first, `let _ =
  x.send(false);` in `terminate` (`quinn/src/connection.rs:1120`, `:1225`, *source*); so the server lifts the gate on
  the future's resolving with no close reason on the connection, and keeps it shut otherwise. (*Corrected 2026-12-25*:
  the gate first lifted on either value, so a message still buffered when a replay's connection ended was read
  ungated; nothing could be sent by then, but the rule did not hold on that path. Lifting on `true` alone also fails: a
  completed dial whose 0-RTT was not accepted gives `false`, and the existing test caught it. The connection's end is
  not reached by a test: nothing is observable once it has ended.) A WebTransport session cannot start in 0-RTT: wtransport awaits
  the handshake before it reads the CONNECT ([`reconnect-0rtt.md`](reconnect-0rtt.md) §(c), *source*); its tickets
  now allow early data too, which it reads only then (*theory*, not tested here).
* **How often:** once per captured flight per server process. rustls takes a stateful ticket out of its store when it
  resumes it (`session_storage.take(ticket)`, `rustls/src/server/tls13.rs:131–133`, *source*), and quinn's token log
  refuses a token seen before (`check_and_insert`, `quinn-proto/src/token.rs:173–180`, *source*).
* **On the wire, without a token valid for the sender's IP:** at most `3×` what the replayer sent and one datagram
  more: 3 × 1 200 + 1 500 = 5 100 B for a one-datagram flight, the test's bound, then nothing more, for a replayer
  cannot finish the handshake (*measured* in `an_ask_in_early_data_is_answered_before_the_handshake_completes`: an
  earlier form of the test read 3 738 B for 1 200 B received).
* **With a token valid for the sender's IP:** no cap. The replay must come from that IP for the token to count, so
  the answer goes to the token's owner: up to the asked frames, the first window 240 000 B before an acknowledgement is
  needed, and loss probes until the idle timeout, 30 s by quinn's default (*derived* from the sources above; the test
  `an_address_token_lifts_the_cap_on_an_early_answer` reads a 64 kB frame whole; the probes' bytes not measured).
* **In memory and on disk:** a replayed `stream_frames` over the whole series is read ahead of its sends as far as
  the send window, quinn's 10 MB by default (`8 * STREAM_RWND`, `config/transport.rs:379`, *source*), held until the
  idle timeout: at most 10 MB for 30 s per replay, and the disk reads behind it (*derived*, not measured).

## Verdict (scope: one host, loopback under a userspace relay at 100 ms, no loss, three synthetic frames)

* **Size:** about 30 product lines in two places of `server.rs` and one feature in `server/Cargo.toml`; two new
  crates. **Risk:** bounded as above; the one rule that matters later, only a read taken from early data, is built
  and tested now on every message before the handshake completes, and kept when the connection ends before it does
  (§Replay), so a message that changes state, or a credential, cannot ride 0-RTT unnoticed.
* **Reach beyond the native ALPN** (*corrected 2026-12-25*: this verdict said "no change to the WebTransport path" and
  "none for a browser"). Changes 1 and 3 are set on the one endpoint every ALPN shares (`build_endpoint`; `Incoming`
  learns the ALPN only after it is accepted), so WebTransport's tickets now allow early data and its dials receive
  address tokens. Early data there is safe: wtransport reads the CONNECT only once the handshake has completed
  (§Replay), and a restart empties the ticket store, so no 0-RTT outlives a change of the server's SETTINGS, which RFC
  9114 §7.2.4.2 forbids: "If 0-RTT data is accepted by the server, its SETTINGS frame MUST NOT reduce any limits or
  alter any values that might be violated by the client with its 0-RTT data." A browser that keeps tokens and sends
  them back would be spared a crowded server's Retry, one round trip: *theory*, whether a browser does is *not
  measured* and not read.
* **Gain:** one round trip to the first byte of a reader's first frame when the reader dialled this server before
  and its ticket is still in the server's store; the whole frame one round trip sooner up to 12 kB only with the tokens too; two round trips on
  a crowded server with the tokens, one with the tokens alone. No gain for a reader new to the server; a browser's
  gain from the tokens is not measured (above). **The store bounds it:** rustls's default store holds 256 tickets for
  the whole server and every handshake, a resumed one too, puts two in it, so a reader's ticket is gone once about
  128 other dials have come since its last (*derived* from the sources in §The three changes; *not measured*). A
  reader returning after a busy hour gains nothing. The store's size is the lever: one line, some hundreds of bytes a
  place (*not measured*).
* **The `early` arm's 262 144 B cell** (the common phone case: tickets and early data with no valid token is what `all`
  becomes for a reader whose address changed since its last visit), owed here until 2026-12-25 and read since
  (§Why the early 262 144 B cell is slower): over 10 rows its last byte is 0.65 `R` later than `base`'s under BBR and
  not later under Cubic, the cause the controller's ProbeRtt at the connection's start, not the 0-RTT changes; the
  first byte comes 1 `R` sooner. On PR 785's clock patch the cost is gone: 3.08 against 3.10.
* **What must be done now:** nothing. None of the three is costly to add later: no wire format, no stored state.
  What reaches WebTransport is above. What would be costly later sits in the client: keeping the ticket and tokens across
  the app's restarts (`ClientConfig::token_store` and rustls's `ClientSessionStore`, *theory*, not built), without
  which the gain exists only within one run of the app.
* **Recommended:** later, with the native client's half; the tokens may come first if crowded servers matter
  sooner, since they earn their round trip alone and need no replay rule. *Provisional* on the two unmeasured
  inputs of `docs/app/decision.md` §3 on `claude/native-transport-decision` (`15ffc0496`), how often a reader opens on an address it
  used before and what one round trip is of a phone's open; on how many dials come between a reader's visits, against
  the ticket store's 128 or so (its size the lever).

## Fixtures and limits

* Three synthetic frames of random bytes (2 000, 12 000, 262 144 B), one series; no clinical fixture enters a count.
* One cloud host, loopback under `link_impair.py` (a userspace relay): no loss, no rate limit, a 100 ms round trip;
  a count of round trips is what is read, never a time a phone's reader waits. Where the host saturates was not
  reached: one session at a time, a few hundred kB.
* The relay's one source address stands for the reader's IP; a real reader's IP changes across networks, and a
  token counts only on the IP it was issued to (`reconnect-0rtt.md` §(a)).
* Built, run and read by one session: no pre-registering session and no advocate per arm, as the row's brief set
  it; ZERO-RTT-SERVER-COST-REVIEW is the blind check.
* The large frame's last byte missed its prediction, its cause not read (§Results).

## For the owner, in plain words

You said whether we take 0-RTT depends on the three server changes. They are built, each on its own, and they are
small: about thirty lines and five small libraries (two, I first wrote: three more come with one of them). Measured on a test link, with the native client keeping what the
server gave it last time, the first byte of the first picture arrives one round trip sooner when the reader has used
this server before, and on a busy server the tokens save a round trip by themselves. That gain lasts only while the
server still remembers the reader: it keeps room for about 128 recent visits by anyone, so a reader coming back
after a busy hour gains nothing unless that room is made larger, which is one line. Nothing changes for a reader
who is new to the server. Two of the changes also reach the browser's connection: it is safe, and a browser might
gain the busy-server round trip too, which nobody has measured. The case that was owed, a large
picture for a phone whose address changed since its last visit, is now read: its first byte comes a round trip sooner
but its last about two thirds of a round trip later. That is not the 0-RTT changes: the server's way of pacing a new
connection sometimes holds back the end of a picture bigger than its first burst, without early data too, and early
data makes that likelier. The fix already waits for your word in PR 785 (the pause at every connection's start);
with it, that picture arrives a round trip sooner than today with or without early data.
The safety rule, that only a request to read a frame may ride the early, replayable data, is built and tested on
every message, including when the connection dies before it is finished, and a replay costs the server at most a few kilobytes on the wire, or
one window of data to the reader's own address. Nothing here needs doing now: each change is as easy to add later.
The real work is in the app, which would have to keep its tickets and tokens between launches. My recommendation is
to take it later, together with that app work, and the tokens first if busy servers become a problem; this branch
is not merged, as the decision is yours.
