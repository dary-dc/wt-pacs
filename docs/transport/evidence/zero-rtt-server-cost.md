# What do the three server changes for 0-RTT cost, and what does each earn alone?

The three changes [`reconnect-0rtt.md`](reconnect-0rtt.md) §(d) designed, built on `claude/zero-rtt-server-cost`
(from `claude/release-v0` at `2b7610d05`), each its own commit, on the native ALPN (`wt-pacs/1`) only: WebTransport
and the WebSocket unchanged. Protocol written and pushed 2026-12-25 by the session that built the changes, before the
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
| 2. `into_0rtt()` on `wt-pacs/1`; before the handshake completes only `request_frame` and `stream_frames` are taken, any other message ends the session | `f3f2ae70f` | 24 added, 6 removed, 5 of them comments | none (`futures-util`, already one) | none a client beyond today's session; a replay's, below |
| 3. address tokens: quinn-proto's `bloom` feature | `7fe0b3833`, `Cargo.lock` at `5d666e138` | one feature and a comment | `fastbloom` 0.17.0 and `siphasher` 1.0.6, both MIT or Apache-2.0; `fastbloom` has no `unsafe`, `siphasher` 12 `unsafe` lines (read, 2026-12-25) | 8 B a token used while the log is a hash set, bounded at 10 MiB for the whole server, then fixed (`bloom_token_log.rs:252`, *source*); two tokens of about 60 B sent a connection (*not measured*) |

Tests, each mutated (the change taken out, the test seen to fail, 2026-12-25), all in `server.rs`:

| test | claim | mutation | failed |
| --- | --- | --- | --- |
| `a_second_native_dial_has_its_early_data_accepted` | a reader's second dial sends its ask in 0-RTT and the server accepts it | change 1 removed | yes: no 0-RTT keys |
| `an_ask_in_early_data_is_answered_before_the_handshake_completes` | behind a relay that lets no handshake finish, the frame's head arrives, and the server sends at most `3×` + one datagram | change 2 removed (`connecting.await`) | yes: no answer in 3 s |
| `only_a_read_is_taken_from_early_data` | `end_stream` then an ask: a frame after the handshake, none in 0-RTT | the refusal removed | yes: a frame came |
| `an_address_token_lifts_the_cap_on_an_early_answer` | a reader holding a token gets the whole 64 kB frame before the handshake completes | change 3 removed | yes: no whole frame |
| `an_address_token_spares_a_crowded_servers_retry` | past half the per-address bound, a dial with a token meets no Retry, one without does | change 3 removed | yes: a Retry |
