# 2026-12-30: a test that shows a connection migrating

Opened by a session at the owner's word. The rules of [`queue-measure-2026-12-22.md`](queue-measure-2026-12-22.md) §Rules of this file and what it refers to hold here unchanged. Nothing is merged and no default changes.

Closes 2027-01-08 23:59 UTC.

*Dates:* the readers take `MM-DD` in the current year, so every row here is `01-01 00:00` (past in either year) and `12-31 23:59` (never past): order comes from `needs` alone.

## Rows

| row | not before | needs | output | latest |
| --- | --- | --- | --- | --- |
| MIGRATION-WITHOUT-REBIND | 01-01 00:00 | — | `lab/migration/` on `claude/migration-without-rebind`, draft PR into `claude/release-v0` | 12-31 23:59 |
| MIGRATION-WITHOUT-REBIND-REVIEW | 01-01 00:00 | MIGRATION-WITHOUT-REBIND done | blind, §Reviews; ends "holds" or fix rows; not merged | 12-31 23:59 |
| MIGRATION-WITHOUT-REBIND-FIX (appended by MIGRATION-WITHOUT-REBIND-REVIEW, 12-30) | 01-01 00:00 | — | two assertions on `claude/migration-without-rebind`, PR 1104 updated | 12-31 23:59 |
| MIGRATION-WITHOUT-REBIND-FIX-REVIEW (appended by MIGRATION-WITHOUT-REBIND-REVIEW, 12-30) | 01-01 00:00 | MIGRATION-WITHOUT-REBIND-FIX done | blind, §Reviews; ends "holds" or fix rows; not merged | 12-31 23:59 |
| MIGRATION-WHAT-DECIDES-IT | 01-01 00:00 | MIGRATION-WITHOUT-REBIND-FIX-REVIEW done | `docs/transport/evidence/migration-by-the-system.md` and its cases in `lab/migration/`, on `claude/migration-what-decides-it`, draft PR into `claude/release-v0` | 12-31 23:59 |
| MIGRATION-WHAT-DECIDES-IT-REVIEW | 01-01 00:00 | MIGRATION-WHAT-DECIDES-IT done | blind, §Reviews; ends "holds" or fix rows; not merged | 12-31 23:59 |
| MIGRATION-WHAT-DECIDES-IT-FIX (appended by MIGRATION-WHAT-DECIDES-IT-REVIEW, 12-31) | 01-01 00:00 | — | B1, B2 (and m1–m5 at no cost) on `claude/migration-what-decides-it`, PR 1105 updated | 12-31 23:59 |
| MIGRATION-WHAT-DECIDES-IT-FIX-REVIEW (appended by MIGRATION-WHAT-DECIDES-IT-REVIEW, 12-31) | 01-01 00:00 | MIGRATION-WHAT-DECIDES-IT-FIX done | blind, §Reviews; ends "holds" or fix rows; not merged | 12-31 23:59 |

## Briefs

### MIGRATION-WITHOUT-REBIND

*What it is for:* the owner learns connection migration from this code, reads it line by line and may rewrite it by hand. It is judged on how little there is and how plainly it reads: names carry the explanation, no framework, no options nobody asked for. Later the same client runs on an Android phone (Wi-Fi to mobile data); nothing is built for that now.
*What it shows:* a quinn client bound to the wildcard address keeps its connection when its network goes, **without `Endpoint::rebind`**: the kernel picks the source address of each packet from the route, so the next packet leaves from the other network, on the same socket and port.
*The proof, three facts read together:* one handshake over the whole run (`accepted_handshakes` at the server); a new client address at the server (`remote_address()`); the same stream, opened once in each direction, whose numbered messages neither skip nor restart, both ways, after the change. A changed address alone could be a reconnect; a finished transfer could be a quiet reconnect.
*Shape.* Two pieces. (1) A short script: two network namespaces joined by two veth links named `wifi` and `lte`, each with its own subnet, the server's address reachable over both, `wifi` preferred; it takes `wifi` down two seconds after the client connects. Take what serves from `lab/switch-client/emulate.sh`. It runs as root on a runner and, without root, under `unshare --user --map-root-user --net --mount --pid --fork --mount-proc`.
(2) One small Rust program, `server` and `client`, on plain quinn at the version the release locks; not the product server, not the switch client (`lab/switch-client`, which binds its socket and moves it itself: another mechanism).

| case | client | must show |
| --- | --- | --- |
| moves | wildcard address, both sides sending | one handshake, a new address, the numbers go on both ways |
| stays (control) | bound to the `wifi` address | no new address; the connection times out |
| reconnects (control) | bound to the `wifi` address, dials again from the wildcard once the first connection closes | two handshakes, a new address, the numbers start again at 0 |
| silent, keep-alive | wildcard, sends nothing; before the cut the server pauses until every packet is acknowledged, after it the server sends again | nothing arrives until the client's keep-alive leaves; then it moves |
| silent, no keep-alive | the same, quinn's default | never moves; times out |

*Known before it starts* (measured 2026-12-30 on quinn-proto 0.11.14, 32 captured runs, veth, no loss or delay, one 1000-byte message each 10 ms, the client only receiving): with a packet not yet acknowledged at the cut (16 runs) the owed ACK left over the second link 26 ms after the last packet received and the connection moved; with none owed (16 runs) the client sent nothing until its 5 s keep-alive, and without a keep-alive never: closed at the 30 s idle limit. So the pause in the silent cases is what makes them the same every run. Shorter timeouts than 30 s are right here; say which.
*Packet numbers:* they go on in a migration and restart at 0 in a reconnect, but are encrypted, and quinn gives them only through its `qlog` feature. Show them if it stays a few lines; otherwise leave them out and say so: the handshake count and the stream's numbers already separate the two.
*Checks.* Each case run 5 times, all cases side by side in their own namespaces, the whole in about a minute; each case's claim asserted by the program, not read by eye; the two controls are the mutants of the first case, and the keep-alive removed is the mutant of the fourth. Said in the README: what an emulated switch shows (behaviour, real kernel and sockets) and what it does not (times, radio, loss, Android's routing rules, a move between an IPv4-only and an IPv6-only network).
*Limits:* `lab/` only, not added to the gate, no change to `server/` or `client/`. Ends with the plain-prose explanation for the owner: what each line of the output means, and the smallest version they could type themselves.

### MIGRATION-WITHOUT-REBIND-REVIEW

Blind, §Reviews. Run it first, then read it. *Asks:* does each case fail when its cause is removed (rebind added, the address bound, the keep-alive dropped, the pause dropped)? Could any run pass without a migration, or by a second connection nobody counted? What can be taken out with the proof intact: name every line, flag and helper that does not serve the table. Is each sentence about quinn or the kernel true of the locked version's source? Ends "holds" or appends one fix row and its review.

### MIGRATION-WITHOUT-REBIND-FIX

*Plan.* From `docs/queue/MIGRATION-WITHOUT-REBIND-REVIEW/review.md` §2: two causes the brief names can be removed
without their case failing. Decided: two facts added to `Facts` in `lab/migration/src/main.rs`, on data the server
already holds; nothing else in the program's shape changes.
1. *Same port.* `same_port`: every connection's port at its end equals its port at the handshake (`s.last.port() ==
   s.from.port()`), expected true in every case. Checked: the review's rebind mutant (`rows/mutants.py rebind`) now
   fails `moves` 5 of 5; `stays` still fails under it.
2. *Moved by the keep-alive.* For `silent-keep-alive`, the move no sooner than `SILENT_SERVER_QUIET.start + KEEP_ALIVE`
   less a margin that clears both clusters the review measured (owed ACK at 2.02–2.10 s, keep-alive at 2.50 s and
   later): simplest, 100 ms, named as a constant with its reason in the README. Ruled out if any as-written run moves
   under the threshold: then say so and take the next simplest (the server records when it fell quiet). Checked: the
   pause-dropped mutant (`nopause`) fails `silent-keep-alive` in the runs that move by an ACK, 20 runs, counted.
3. Take out what serves no row (review §4): the client's two `ended:` prints; bound the two `until` loops in `run.sh`
   so a run that never connects fails. `server's 0..N` and the knobs stay or go at the fixer's word, said in the PR.
4. README: the asserted column and the cause-removed table gain the two rows; *measured* rerun, 25 runs, the rows file
   replaced with a dated section. Every case still 5 of 5 as written. `lab/` only, not in the gate.

### MIGRATION-WITHOUT-REBIND-FIX-REVIEW

Blind, §Reviews. Run first, then read. *Asks:* do the rebind and pause-dropped mutants now fail `moves` and
`silent-keep-alive`; does every as-written case still pass 5 of 5; is the threshold clear of both measured clusters;
did anything outside `lab/migration/` change. Ends "holds" or appends one fix row and its review.

### MIGRATION-WHAT-DECIDES-IT

*Question, one:* a client that never calls `rebind` loses its network: what decides whether its connection goes on, and how soon?
*Expected answer, to be tried and not assumed:* it goes on when the client sends its next packet, if by then a route exists and the idle limit has not passed. *Decides:* what a client of ours must set (a keep-alive, how long) and what a reader waits.
*Builds on* `claude/migration-without-rebind` (PR 1104), merged in. Its five cases and its README's first table stay as they are; the new cases reuse its script and program, in a second table, and are left out if one would need a new mechanism.

| case | expected |
| --- | --- |
| a gap shorter than the idle limit: no network, then `lte` | moves, on the first packet sent after `lte` is up: a keep-alive, or a probe whose interval has been doubling |
| a gap longer than the idle limit | closed before `lte` is up |
| the route moves to `lte`, `wifi` stays up | moves, no number late |
| `wifi` goes and comes back with the same address | goes on with no new address: survived, not a migration |
| a TCP connection across the same loss of `wifi` | one SYN in the whole run; the same bytes sent again from the old address over `lte`, at growing intervals, never answered |
| `moves`, over IPv6 | as over IPv4 |

*A client that only receives,* theory first, its predictions pushed before a run. In quinn an ACK leaves at the second packet, or 25 ms (`max_ack_delay`) after a lone one; an owed ACK is what moves such a client at once. So the share of cuts that find one owed should be the share of time one is owed: about 1/2 for single packets 10 ms apart, 25 ms over the spacing for packets further apart than 25 ms (1/2 at 50 ms, 1/4 at 100 ms).
Run 40 cuts at each of the three spacings, at moments spread evenly over the spacing, and 40 on a download at full speed, where flow-control updates may also be owed: they are not only acknowledgements, so an unanswered one is sent again (RFC 9002 §6.2). Give each share with its count and say what the prediction missed. The share is a property of the traffic, not of quinn: say so in the page.
*Packet numbers, once:* with quinn's `qlog` feature, one `moves` run and one `reconnects` run, showing that packet numbers go on in the first and restart in the second, beside the stream's own numbers. It answers whether the stream's numbers can be trusted: quote RFC 9000 on both (§2 and §2.2 for streams, §12.3 for packet numbers) and say what each proves and what neither does without the handshake count. The feature stays out of the default build.
*Limits:* `lab/` and `docs/` only; not in the gate; no change to `server/` or `client/`; behaviour, not a phone's times; the page names the fixture. The page also points at what exists: `lab/switch-client`, `docs/native/evidence/migration-arms-emulated.md`. Ends with the plain-prose explanation for the owner.

### MIGRATION-WHAT-DECIDES-IT-REVIEW

Blind, §Reviews. Run first, then read. Recompute each share from the rows; one mutant per new case; each sentence on quinn, TCP or the kernel checked at its source. Says what could be cut. Ends "holds" or one fix row and its review.

### MIGRATION-WHAT-DECIDES-IT-FIX (appended by MIGRATION-WHAT-DECIDES-IT-REVIEW, 2026-12-31)

*Plan:* decided by `docs/queue/MIGRATION-WHAT-DECIDES-IT-REVIEW/findings.md`; on `claude/migration-what-decides-it`, `docs/` and `lab/migration/` only, no new case or mechanism.
1. B1: rewrite page §4's TCP paragraph and the README's `tcp` result in place, marked corrected: a retransmission is refused in `__tcp_retransmit_skb` (`rebuild_header`, `tcp_output.c:3522`), uncounted; `IpOutNoRoutes` counts the new writes (`__ip_queue_xmit`); `backoff` from the RTO or the probe timer by whether a segment was unacked. Check each at v6.18's source, quoted verbatim. Close §7's "address kept" limit with the review's measured `tcp` mutant (`mutants.txt`: `lte` 5 packets, `TcpRetransSegs` 2–3), cited as the review's rows, or rerun it as a fourth `tcp` variant only if it needs no new mechanism.
2. B2: in `docs/native/design.md`, the §Decided 15 s ping row and §Open 2's "neither" option each name the page and the *derived* bound (an idle reader that owes nothing waits up to its keep-alive after a change, so up to about 15 s), labelled not run at 15 s. Grep `docs/app`, `docs/native`, `docs/client` for other keep-alive figures resting on this and correct each the same way.
3. m1–m5 and the cut (two tiny gz files into the text rows) if each costs a line. Simplest form: wording only.
Check: the review's B1 quotes found at v6.18; every changed line listed in the result; the line doc's size step on the merged tree.

### MIGRATION-WHAT-DECIDES-IT-FIX-REVIEW (appended by MIGRATION-WHAT-DECIDES-IT-REVIEW, 2026-12-31)

Blind, §Reviews. Are B1 and B2 closed at their sources (the kernel's v6.18 files, `docs/native/design.md`); did anything but the named lines change; does every derived figure say so. Ends "holds" or one fix row and its review.
