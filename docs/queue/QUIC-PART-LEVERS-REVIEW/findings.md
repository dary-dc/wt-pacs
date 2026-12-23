# QUIC-PART-LEVERS-REVIEW: findings

Reviewed 2026-12-23 by a session that wrote none of the work: `docs/native/evidence/quic-part-levers.md` on
`claude/quic-part-levers` at `dac30f484` (draft PR 711 into `claude/release-v0`), base `d38be878b`. Merges onto
`origin/claude/release-v0` without conflict; `docs/lines/native.md` 9 348 bytes, inside 12 288. Nothing built or run
here, as for the page.

## What was re-read, and holds

* **The five sources, re-fetched 2026-12-23**: every sha256 prefix in the page's table matches (quinn-proto 0.11.19
  `0e750cca55fe`, RFC 9000 `f88aae47f8b1`, socket(7) `45a08136d02b`, `sock_reuseport.c` v6.12 `4822e988a545`,
  draft-ietf-quic-load-balancers-21 `3510ae6292c6`).
* **Every quinn citation at its line**: `config/mod.rs:77` (`cid_generator`), `:96–99` (1472 default), `config/transport.rs:242–243`,
  `:384` (333 ms), `:514–515`, `:682–683`, `:750` (1452); `connection/mod.rs:2980–2986` (ACK_FREQUENCY handled),
  `:3069–3080` (a new `PathData` keeping the peer's bound); `transport_parameters.rs:174–176`; `lib.rs:334` (1 ms);
  `paths.rs:72` (`RttEstimator::new(initial_rtt)`); `ack_frequency.rs:96, :155` (`MAX_RTT_ERROR` 0.2); the test
  `migrate_detects_new_mtu_and_respects_original_peer_max_udp_payload_size` (`tests/mod.rs:2912`); `cid_generator.rs:13`.
* **Every external quote verbatim**: RFC 9000 §9 and §9.5; socket(7)'s three; `sock_reuseport.c:563`; the draft's §9.1.
* **Every repository quote at `d38be878b`**: `adr/disk-access.md:765`, `ARCHITECTURE.md:1825–1831, :1648`,
  `CLIENTS.md:421–437`, `native/quic.md:272–273, :615, :632–639`, `transport-conclusions.md:59, :2483, :2665, :2673–2674,
  :2692`, §9 item 6, `native-migration.md:145–146`, `migration-arms-emulated.md:105` (I3, 3 of 3). The server's
  `initial_rtt` default is quinn's (`tuning.rs`, `docs/defaults.md:40`), so §1.3's 333 ms holds for the server's side.
* **The brief's seven entries** map: R66 → §1.1, R119 → §1.2, R144, C10, N52 → §1.3, N47 → §1.4, R114 → §1.5.
  Labels (source, theory, derived, measured) are where the claims are.

## Blocker

**B1. A lever closed for a browser, with a direct bearing on a network change, is missed: the client's keep-alive
(RULED-OUT-RECHECK R10).** Closed because "the WebTransport API exposes no keep-alive knob at all"
(`docs/adr/transport-idle-sessions.md:26`). A quinn peer has it: `TransportConfig::keep_alive_interval`, "`None` to
disable, which is the default. Only one side of any given connection needs keep-alive enabled … Must be set lower
than the idle_timeout of both peers" (quinn-proto 0.11.19 `config/transport.rs:261–266`). The network-change work
already says what it would change: "C0 is a dead arm during a fill on Wi-Fi lost, in a client that sends no keep-alive
(the switch client sets none; quinn's default is none) … *Theory*, not run: a keep-alive under the idle timeout would
move C0 at its first PING" (`docs/native/evidence/migration-arms-emulated.md:217–223`, 78 of 80 stalls). Of the
page's levers this is the one most likely to change a move's outcome, and the page's decision table has no row for it.

## Major

**M1. §1.5's cost understates the steering design: an encrypted connection ID cannot be read by the program the
design names, at the page's own kernel version.** The page puts the index in a reuseport cBPF/eBPF program and, for
RFC 9000 §5.1, names the draft's encrypted server-ID format "the way to meet §5.1"; §3 tells the owner "Linux can do
that routing. The IDs must then be encrypted." At v6.12 the BPF crypto kfuncs are registered for
`BPF_PROG_TYPE_SCHED_CLS`, `SCHED_ACT`, `XDP` and `SYSCALL` only (`kernel/bpf/crypto.c:383–386`, sha256
`42224d219be6`), not `SK_REUSEPORT`; cBPF has none. So the two do not combine as written (theory, from source): the fix
states the options (a plaintext index, which RFC 9000 §5.1's "MUST NOT contain any information … to correlate"
forbids at any W > 1; AES written in BPF bytecode; a TC stage with the kfuncs that assigns the socket; or a userspace
demux) and what each costs, labelled theory. The verdict (back only with steering, only for server CPU) need not move.

## Minor (for the fix, or the end-of-file gathering)

* **m1. Two more levers closed for a browser, missed, little bearing on a change:** FEC (N84: "needs the receiver to
  decode: no browser's QUIC does", `transport-conclusions.md:748`) and a forecasting receiver for Sprout-like
  controllers (N83, `transport-conclusions.md:747`). One line each in §2's table: back or not for A and C, and no bearing on a move (theory).
* **m2. Two read and found to stay closed, worth one line so the next reader does not redo them:** RESET_STREAM_AT
  (R28; quinn-proto 0.11.19 has no such frame in `frame.rs`, so a quinn peer changes nothing) and the client's
  congestion controller (C9: a quinn client sets its own, but it shapes only the uplink's asks).
* **m3. §1.1 wording:** "quinn's own default sets the peer's bound" — the 1 472 is each endpoint's own advertised
  `max_udp_payload_size`; the server's discovery toward a client is also capped by the server's `upper_bound` 1 452, so
  a client advertising 4 000 changes nothing until the server's bound is raised too.
* **n1.** quinn resets the path also on an IPv6 port-only rebind (`connection/mod.rs:3068`: `from_previous` only when
  `remote.is_ipv4()` and the IP is the same); §1.3's "on a new IP address" is true but narrower than the code.

Ready to merge: no. Fix rows QUIC-PART-LEVERS-FIX and QUIC-PART-LEVERS-FIX-REVIEW appended.
