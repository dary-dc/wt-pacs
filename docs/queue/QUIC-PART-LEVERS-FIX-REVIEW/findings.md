# QUIC-PART-LEVERS-FIX-REVIEW: findings

Reviewed 2026-12-23 by a session that wrote none of the work: `claude/quic-part-levers` at `badf76cfe` (PR 711),
against `dac30f484` (the reviewed page) and `docs/queue/QUIC-PART-LEVERS-REVIEW/findings.md`. Nothing built or run, as
for the page. Merged `--no-ff` onto `claude/release-v0` (`d38be878b`) in a scratch tree: no conflict, three files,
`docs/lines/native.md` 9 451 bytes (inside 12 288), `check_links.py` the base's 3 unresolved.

## Closed, re-read at the source

* **B1** (§1.6, §2's row, §3, design Open 2). quinn-proto 0.11.19 (crates.io tarball, re-fetched):
  `config/transport.rs:261–266` verbatim; `:376` `max_idle_timeout: Some(VarInt(30_000))`; `connection/mod.rs:1938`
  (`reset_keep_alive` in `on_packet_authenticated`, its only caller: the timer restarts on receipt only),
  `:1995–2000`, `:1205–1207` (`Timer::KeepAlive` → `self.ping()`). Repository: `adr/transport-idle-sessions.md:26`,
  `migration-arms-emulated.md:217–223`, `lab/switch-client/README.md:108` ("the next ask left from b's address"),
  `tuning.rs:92–93` (`max_idle_timeout_ms: None`, `keep_alive_interval_ms: None`), `--mode none`, `emulate.sh`: all found.
  Design Open 2 gains an option labelled theory, no verdict moved, as the fix's brief allows. Native has no `design.html`.
* **M1** (§1.5, §3). `kernel/bpf/crypto.c` v6.12 sha256 prefix `42224d219be6` matches; `:383–386` register the kfuncs
  for `SCHED_CLS`, `SCHED_ACT`, `XDP`, and `SYSCALL` (init set) only. The four options are the findings', labelled
  theory, the *was* given. But see N1.
* **m1, m2**: `transport-conclusions.md:747` and `:748` quoted verbatim; `frame.rs` has no `RESET_STREAM_AT`
  (case-insensitive grep, empty); `config/transport.rs:333` `congestion_controller_factory`; `CLIENTS.md:72–73` verbatim.
* **m3**: `config/mod.rs:60, :96–99`, `tuning.rs` sets neither `max_udp_payload_size` nor an MTU bound. Holds.
* **n1**: `connection/mod.rs:3068` (`remote.is_ipv4() && remote.ip() == self.path.remote.ip()`). Holds, in §1.1 and §1.3.
* **Nothing else changed**: the diff is the three files; the value-statement clause and the line doc follow from B1.

## Major

**N1. §1.5's option 3, new in the fix, does not work as written at the page's own kernel version.** It says a TC
(`SCHED_CLS`) program "decrypts the ID and assigns the socket". At v6.12 a socket assigned from TC to an unconnected
UDP socket in a reuseport group is re-selected: `inet_steal_sock` (`include/net/inet_hashtables.h`, v6.12, sha256
`be728da1a31c`) returns a prefetched UDP socket as is only when `sk->sk_state != TCP_CLOSE`, and otherwise calls
`inet_lookup_reuseport`, which, `if (sk->sk_reuseport)`, runs `reuseport_select_sock` (`net/ipv4/inet_hashtables.c`
`:351–367`, sha256 `3f6571db1137`); UDP's receive takes that path (`net/ipv4/udp.c:2425`, sha256 `aef73b6f1327`). A
quinn server endpoint's socket is unconnected, so the TC program's choice is replaced by the group's program or hash,
the very lottery steering exists to avoid (source; the consequence theory). Option 3 needs either sockets outside a
reuseport group, or a hand-off the reuseport program reads (a map the TC stage writes for that packet), each with its
cost, labelled theory, not built. §3's "a second program in front of it" moves with it. The verdict (back only with
steering, only for server CPU) does not move.

Ready to merge: no. Fix rows QUIC-PART-LEVERS-FIX-2 and QUIC-PART-LEVERS-FIX-2-REVIEW appended.
