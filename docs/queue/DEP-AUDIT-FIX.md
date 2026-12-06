state: started
started: 2026-12-06 05:06 UTC
heartbeat: 2026-12-06 05:26 UTC
by: fDRBC479
outputs: claude/dep-audit (1923e9869 B1, 3828400d4 B2, then the documents); DEP-AUDIT-FIX/b1-at-0.11.18.txt, b2-at-0.11.19.txt; DEP-AUDIT.md corrected in place
## Resume

Pushed: B1, B2, the documents and the live pointers to the renamed patch on claude/dep-audit; DEP-AUDIT.md corrected in place here. The gate --quick running (first run found 3 stale patch links, fixed). Next: its result, then state done.

## B2: what 0.11.18 -> 0.11.19 changes, and which cells it could move (*derived*)

The patches exist for the server's handshake flight (`docs/ARCHITECTURE.md` §Early SETTINGS, §What early SETTINGS cost: probe-every-space) and a repeated client Initial (`docs/transport/transport-conclusions.md` §Answering a repeated Initial: reply-repeated-initial, off by default); quinn's mtu-gso patch is unchanged (quinn stays 0.11.11: its manifest asks quinn-proto `^0.11.15`). The cells they move: the first flight's arrival on a lossy start (the lost-flight and early-SETTINGS dial cells) and the GSO batch. The crate diff (`diff -r` of the two crates.io archives, `src/` less tests, 5 files) changes:

1. **Initial padding** (`connection/mod.rs`): `builder.pad_to(MIN_INITIAL_SIZE)` becomes `builder.pad_to(min_mtu)`, with `let min_mtu = Ord::min(self.config.min_mtu, self.path.current_mtu());` (line 478). `MIN_INITIAL_SIZE: u16 = 1200` (`lib.rs` 330); `min_mtu: INITIAL_MTU` is the default (`config/transport.rs` 386), `INITIAL_MTU: u16 = 1200` (`lib.rs` 332); nothing in `server/`, `client/`, `lab/`, `patched/` or wtransport 0.7.2's built source calls `min_mtu` (grep). `current_mtu` starts at `initial_mtu` (default 1200) and a peer's `max_udp_payload_size` under 1200 is refused (`transport_parameters.rs` 513). So `min_mtu` is 1200 on every connection: the same padding.
2. **The loss probe's clamp**: `std::cmp::min(segment_size, usize::from(INITIAL_MTU))` becomes `std::cmp::min(segment_size, usize::from(min_mtu))`: 1200 both, by 1. The probe-every-space patch adds probes through this path; their size is unchanged.
3. **The ACKs before a CONNECTION_CLOSE** get `builder.max_size - frame::ConnectionClose::SIZE_BOUND` as their budget, and a `debug_assert!` goes: only when a connection closes; no timed cell measures a close.
4. **`PacketBuilder::new`** kills the connection when "Initial token leaves insufficient packet space": only an Initial whose token leaves under `max(Crypto::SIZE_BOUND + 1, ConnectionClose::SIZE_BOUND)` bytes; the server's Initials carry no token, and its NEW_TOKEN/Retry tokens are far smaller.
5. **`received_max_stream_data`** validates a bidirectional stream id (`validate_receive_id`) and `on_stream_frame` refuses to open past `max_remote`: only a frame naming a stream past the peer's limit, which a conforming peer never sends. This is the RUSTSEC-2026-0523 fix.

So the port moves no cell on a conforming peer with the server's settings, and none was timed (*derived*, from the diff quoted). The patches' own tests pass on 0.11.19 (*measured*, `cargo test --locked -p series-server`, 153 + 7 + 1 green): `a_lost_first_flight_is_repeated_whole`, `a_repeated_initial_draws_the_lost_flight_at_once`, `a_second_repeated_initial_draws_only_an_ack`, `a_client_hello_in_two_datagrams_still_gets_its_session`, `settings_ride_the_handshake_flight` (and `_from_a_quic_connecting`), `tests/gso_cap.rs`.

## B1

`scripts/dep_audit.py` reads the patched crates from `Cargo.toml`'s `[patch.crates-io]` and each one's version from `scripts/patch_crate.sh CRATE --version` (new; the version and checksum stay in that one case statement), and hands `cargo audit` a copy of each lock in which each patched path package is its crates.io original (`source` added, version as patched from). Shipped is matched by name for those. *Measured*: at 1923e9869 (B1 on the parent's quinn-proto 0.11.18) exit 1, quinn-proto 0.11.18 RUSTSEC-2026-0523 and -0524 SHIPPED (`DEP-AUDIT-FIX/b1-at-0.11.18.txt`); the mutant with the rewrite removed (the lock passed as read): exit 0, "no known vulnerability in a shipped dependency". At 3828400d4 (0.11.19): exit 0 (`b2-at-0.11.19.txt`).
