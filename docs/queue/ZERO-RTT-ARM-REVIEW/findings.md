# ZERO-RTT-ARM-REVIEW: findings

Reviewed 2026-12-24 21:20–22:05 UTC, blind (this session wrote none of ZERO-RTT-ARM, `decision.md` or `reconnect-0rtt`).
The work under review: ZERO-RTT-ARM's verdict, "no 0-RTT arm for N; nothing built" (`docs/queue/ZERO-RTT-ARM.md` §Result).
Nothing was built, so there are no tests to rerun and no mutants to redo; the review rereads the reading.

**Verdict: the verdict holds for N. No blocker.** M1 and M2 change its reasons and its scope, not its answer.

## What was checked, and how

* **Every quote, at its pin** (*source*). `docs/app/decision.md` at `985f1eb9a` (still the tip of `claude/native-transport-decision`,
  PR 823), §3, line 130: "**What is left once the connection migrates.** None: a moved connection is not a new one. With a ready
  connection on the other network, none either: the dial ended before the ask (there §(e), *theory*)." — verbatim.
  `docs/transport/evidence/reconnect-0rtt.md` at `d90d0e217`, §(e) line 225, "| native QUIC migrating | not a new connection: 0 | 0 | 0 |",
  and lines 265–266, "for a native reconnect it is worth little on a quiet server and one or two round trips on a busy one, which is
  not by itself a reason to prefer reconnecting over migrating." — verbatim. The decision review's findings
  (`docs/queue/NATIVE-TRANSPORT-DECISION-REVIEW/findings.md`) name §3 nowhere; NATIVE-TRANSPORT-DECISION-FIX's brief does not touch it.
* **The server refuses 0-RTT today** (*source*, read, not run). `claude/release-v0`'s `build_endpoint`
  (`server/src/transport/server.rs`) takes `wtransport::tls::server::build_default_tls_config` and adds ALPNs only; wtransport 0.7.2's
  `build_default_tls_config` (`src/tls.rs`) sets no `max_early_data_size`, `ticketer` or `session_storage`, so rustls 0.23.46's
  defaults hold (`src/server/builder.rs:113–123`): `max_early_data_size: 0`, `ticketer: NeverProducesTickets`,
  `session_storage: ServerSessionMemoryCache::new(256)`, `send_tls13_tickets: 2`. With 0, "early_data is [not] allowed at all"
  (`src/server/tls13.rs:668–670`). The native branch awaits the handshake (`connecting.await`, `server.rs` `handle_incoming`).
  `Cargo.lock` holds no `fastbloom`, so quinn's `bloom` feature, though in the patched crates' `default`, is not built: change (3) of
  `reconnect-0rtt` §(d) is still a change. The rustls and quinn lines `reconnect-0rtt` §(c)–(d) quote (`tls13.rs:670–671`, `:131–133`,
  `:1359`, `:1371`; `quinn-proto/src/crypto/rustls.rs:435–436`) were found at those lines in the published crates.
* **The arithmetic** (*derived*, recomputed). One `R` against the re-dial's 1.43–2.65 s: 49/2650 = 1.8 %, 111/1430 = 7.8 %, so
  "2–8 %" holds for Wi-Fi lost (new path mobile, `R` 49–111 ms); for mobile to Wi-Fi (`R` 33–48 ms) it is 1.2–3.4 % (n1).
  `F` > 12 000 B ≫ `A` ≈ 3.3 KB: as `reconnect-0rtt` §(e) gives it, from the 12-10 phone rows' slow-start rounds; not re-derived here.

## Replay, attacked first (the brief)

No server change was made, so the attack is on the change the verdict declines (`reconnect-0rtt` §(d)) and on decision §3's
"a replay costs a disk read and at most three times its bytes" (*theory* throughout; quinn-proto 0.11.19 and rustls 0.23.46 read).

* **How many times early data runs.** Stateful tickets are taken, not read (`session_storage.take(ticket)`): within one server
  process a captured flight's 0-RTT is accepted once, by whichever copy arrives first. A replayer who wins the race costs the
  genuine client its 0-RTT (it falls back to 1-RTT and resends), so a read runs at most twice. Holds.
* **What one accepted replay can make the server do: more than "a disk read".** A replayed `stream_frames` names a fill to the series'
  last frame. The fill's sends cannot leave past the 3× budget, but quinn accepts writes into a stream until
  `write_limit = (max_data − data_sent).min(send_window − buffered_data)` (`connection/streams/state.rs:842–846`), not until they are sent;
  `send_window` defaults to `8 * STREAM_RWND` = 10 MB (`config/transport.rs:370–379`; the server sets none in production), and
  `max_data` comes from the replayed ClientHello's own transport parameters. So one replay can read up to about 10 MB of frames from
  disk into pool buffers and hold them until the handshake times out (30 s, `WIRE.md` §How many sessions a server admits). m1.
* **Why that is still not a reason against 0-RTT here.** The native ALPN serves any client with no credential (`serve_raw` takes
  `store_for("")` and reads asks; no origin check, no write): a sender with its own connection can cause the same reads and hold the
  same buffers for longer, legitimately. A replay grants nothing a fresh dial lacks, costs a captured flight per use, and its
  admission place is charged as a spoofed Initial's is today. The decision's conclusion (replay answered for reads) holds; its
  wording undercounts the cost.

## Findings

* **M1 (major, not blocking): the stated reason "neither case is N's" is wrong for arm `F`; the numbers it rests on are right.**
  ZERO-RTT-ARM: "N's direction migrates or dials ahead on the OS event, so neither case is N's." N runs `F` (PHONE-PLAN-NATIVE
  page B3: "reconnect on the OS's signal"; NATIVE-KEEP-ALIVE-ARM's row: "`F` is `D1`"), and B3 voids every round with no frame in
  flight at the switch: each counted round of `F` is a re-dial with a frame owed, the one case 0-RTT addresses, not the "dialled on
  the OS event, nothing asked" row of `reconnect-0rtt` §(e). The verdict survives on that row's own figure: below half a bound,
  ≈ 0 for frames > 12 000 B; the sitting's server is quiet; and quinn's client keeps tokens by server name (two), issued on the path
  just lost, so after Wi-Fi is lost none is valid for the new mobile address (`reconnect-0rtt` §(a), *source* per step, *theory* as a
  whole). The reason should read so. Folded into ZERO-RTT-AT-OPEN.
* **M2 (major, not blocking for N): the open on a network used before is omitted, and "earn nothing to keep" is broader than N.**
  Decision §3: "At the open: one `R` when the first answer fits the unvalidated budget (≈ 3.3 KB), otherwise nearly nothing". Its own
  source's §(a) table gives "0-RTT request with a token valid for this IP | 1, no cap" (*theory*): an app opened again on the same
  Wi-Fi, its address unchanged, holds a token quinn issued there, and with §(d)'s three changes its first frame arrives one `R`
  (33–111 ms on the 12-10 rows' paths, *derived*) sooner whatever its size. The open's whole wait is not measured, so the share is
  unknown. ZERO-RTT-ARM's "the three server changes it would need ... earn nothing to keep" is scoped to N's switch; at the open it is
  unweighed. Action: ZERO-RTT-AT-OPEN and its review, appended (theory on the decision page, nothing built).
* **m1: decision §3's replay cost** should read: up to the send window (10 MB by quinn's default) read and held to the handshake
  timeout, no more than any dial on the native ALPN can cause. In ZERO-RTT-AT-OPEN.
* **m2: the table and §3 disagree.** Row 3: "needs two server changes"; §3 lists three (early data, `into_0rtt()`, `bloom`; the
  third only for tokens). M2 makes the third the one that matters at the open. In ZERO-RTT-AT-OPEN.
* **n1:** "One `R` is 2–8 % of the measured re-dial's wait" is Wi-Fi lost's; mobile to Wi-Fi gives 1.2–3.4 % (derived above).

## Fixtures and limits

Nothing run. Sources: the repository at `985f1eb9a`, `d90d0e217` and `claude/release-v0` (fetched 2026-12-24 21:17 UTC); the
crates rustls 0.23.46, quinn-proto 0.11.19 and wtransport 0.7.2 as published on crates.io, read 2026-12-24. Every time is the decision
page's or `reconnect-0rtt`'s arithmetic on the 2026-12-10 phone rows (one phone, a quiet server); nothing here is measured.

## For the owner, in plain words

The earlier row was right not to build 0-RTT for the network-change sitting, but partly for the wrong reason: one of that sitting's
arms does reconnect with a picture still owed, which is where 0-RTT could help. It still would not help there, because the picture is
too large for what the server may send early and the phone has no pass for its new network. Where it might help is somewhere nobody
weighed: opening the app again at home, where the phone already holds a pass from the server, could get the first picture one
round trip sooner (a few hundredths of a second to a tenth). A short theory row now writes that case into the decision page so you can
judge it; nothing is built. A replayed request costs the server more than the page says, but no more than any connection can already.
