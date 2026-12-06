state: done
started: 2026-12-06 05:06 UTC
heartbeat: 2026-12-06 05:28 UTC
by: fDRBC479
outputs: claude/dep-audit 3c8309ba9 (1923e9869 B1, 3828400d4 B2, 4 documents commits after); DEP-AUDIT-FIX/b1-at-0.11.18.txt, b2-at-0.11.19.txt, gate-quick.log; DEP-AUDIT.md corrected in place; no PR (the brief names none); not merged
## Resume

Done 2026-12-06 05:28 UTC. Nothing to resume; DEP-AUDIT-FIX-REVIEW is due.

## Result

* **B1 closed.** `scripts/dep_audit.py` audits the three `[patch.crates-io]` crates as their crates.io originals, each version read from `scripts/patch_crate.sh CRATE --version` (one place). At 1923e9869 (quinn-proto still 0.11.18) the step exits 1 with RUSTSEC-2026-0523 and -0524 SHIPPED; with the rewrite removed it exits 0 again (mutant killed). *Measured*, files below.
* **B2 closed.** quinn-proto 0.11.18 -> 0.11.19 (3828400d4): both patches apply with line offsets only, bodies and context unchanged, renamed; `patch_crate.sh` version and checksum `0e750cca...`; the manifest differs upstream only in its version; quinn stays 0.11.11 (it asks `^0.11.15`), so 0.11.12's changes are not needed. The four locks follow (the lab's two registry locks too), `deploy/THIRD_PARTY_NOTICES` rewritten; the step exits 0.
* **Timing**: none run. The diff cannot move a cell the patches serve with the server's settings (*derived*, §B2 below: the new Initial padding and probe clamp are `min(min_mtu, current_mtu)` = 1200 = the old constants; the rest acts only on a close, an oversized Initial token or an illegal MAX_STREAM_DATA). The patches' tests pass on 0.11.19 (*measured*).
* **Documents**: `docs/lines/release.md`'s DEP-AUDIT line corrected in place and this fix added; `docs/levers.md`'s pins; the gate step's text (m1: the drift rule stated); three live links to the renamed patch; `DEP-AUDIT.md` here corrected in place (m2), dated.
* **Gate** `--quick`: OK in 718 s, one skip (nested Firefox workers, no FIREFOX_PATH) (`DEP-AUDIT-FIX/gate-quick.log`), at 3c8309ba9 with the prerequisites built here.
* **Fixtures and limits**: no fixture; one Linux x86-64 container; RustSec database and crates.io as of 2026-12-06 05:30 UTC; reach of -0523 *derived* (DEP-AUDIT-REVIEW), not exercised; no build for Apple, BSD or Windows; the lab rigs' numbers were not re-run on 0.11.19.

**For the owner, in plain words.** The security check added yesterday asks a public list of known holes about every library we ship, but it skipped our three patched copies of the QUIC libraries, because it only recognises libraries fetched from the public registry. It now looks each copy up under the public version it was made from, and so it caught a real hole in quinn-proto 0.11.18: a peer could make the server think more than a trillion streams were open. The fixed release, 0.11.19, takes our two small patches unchanged (only their line numbers moved), so the server now uses it. The fix changes how big a few start-of-connection packets may be, but only when a setting we never change is changed; with ours they are byte for byte the same size, so nothing we time can move, and the tests that guard each of our patches still pass. Nothing is merged; the review comes next.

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
