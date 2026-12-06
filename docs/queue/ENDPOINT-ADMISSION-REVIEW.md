state: done
started: 2026-12-06 03:16 UTC
heartbeat: 2026-12-06 03:23 UTC
by: GEs4qi1t
outputs: findings in this file; the probe in docs/queue/ENDPOINT-ADMISSION-REVIEW/probe.rs; ENDPOINT-ADMISSION-FIX and its review appended. Nothing merged.
## Result

Read blind: `claude/endpoint-admission` at `680dd09d0` against `claude/release-2026-12-07` `972b5fe3b` (8 commits, 16 files).
**One blocker (B1), three minors.** The fix loop is started: ENDPOINT-ADMISSION-FIX and ENDPOINT-ADMISSION-FIX-REVIEW appended.

**B1. A place is taken for an address nobody has proved, and held 30 s: a few datagrams lock every reader out.**
The accept loop admits on `incoming.remote_address()` before the address is validated, and the place stays taken until
the handshake ends, which for a dial that never answers is quinn's idle timeout (30 s; the server sets none).
Sources, verbatim. quinn 0.11.11 `src/incoming.rs` (the patched build's source): `remote_address_validated` "Whether the
socket address that is initiating this connection has been validated ... This means that the sender of the initial packet
has proved that they can receive traffic sent to `self.remote_address()`."; `retry` "Respond with a retry packet,
requiring the client to retry with address validation". RFC 9000 §8: "a packet is sent to a server with spoofed source
address information that identifies a victim"; §8.1.2: "Upon receiving the client's Initial packet, the server can request
address validation by sending a Retry packet (Section 17.2.5) containing a token."
*Measured* (this review, loopback, debug build, the branch's own test harness; probe.rs, not committed to the branch):
`--max-sessions 4`, four relays on 127.0.0.10-13 each forward one client Initial (1200 bytes) and nothing after; an honest
dial is then refused ("the server refused to accept a new connection") at every try from 0 to 28.1 s and opens at 30.1 s.
*Derived* for the defaults: 64 datagrams (77 kB) every 30 s with a victim's source address (a clinic's NAT) lock that
address out; 1024 datagrams (1.2 MB, about 330 kbit/s) every 30 s lock everyone out. Off the path, with spoofed sources,
no reply needed. *Theory*: before the bound the same datagrams cost 1024 handshakes and refused no one, so the bound
turns a cost into a lockout. Not measured: spoofed sources (the relays stand in for them), a real link, a release build.
Fix options for the FIX row: (a) **recommended**: when the address is not validated and the places taken pass a threshold
(say half of either bound), `Incoming::retry()` and admit only the validated dial; an unloaded server keeps one round trip,
a loaded one pays one more only for new dials, spoofed Initials hold at most the threshold; (b) retry always: one more
round trip on every first picture, against README §Purpose; (c) take the place when the handshake completes: a refused
dial then costs a TLS handshake, against the brief. A shorter handshake deadline shortens the hold but does not close it.

**M1.** Every refusal logs at `info` and the server's filter is `series_server=info` (`server/src/main.rs:15`): a flood of
Initials is a flood of log lines on the host's disk. *Theory*. A count per interval, or `debug`, would do.
**M2.** The /64 key does not protect the in-all bound from one IPv6 subscriber: a /56 holds 256 /64s, so 16 of them reach
1024 (*derived*). Any in-all bound is exhaustible by a spread client; WIRE.md should say so.
**M3.** WIRE.md's "refused before the server spends a handshake on it" is true; it should also say that a place is held from
the first Initial to the handshake's end, which is B1's surface. Part of B1's doc fix.
Owed, not a finding: the draft PR into `claude/release-2026-12-07` (pr-body.md); ENDPOINT-ADMISSION-FIX opens it.

**Checked and holding.** Server suites green on `680dd09d0`: default 157+7+1, `telemetry` 160+7+1, `lab-levers` 164+7+1;
`--no-default-features` checks; comment budget ok. `scripts/gate.sh --quick` **not run whole**: its prerequisites step stops on
the missing WASM client build (no wasm-pack nor wasm32 target here); the branch touches no client file. Three mutants of
my own, each killed: the QUIC admit skipped (e2e fails), the WebSocket admit skipped (e2e fails), the per-address `>=` made
`>` (two unit tests fail). The timed cell recomputed from cell.tsv: medians 1.9 / 1.9 / 1.85 ms open, 2.2 ms first byte,
tip slower in 8 of 20 pairs, A/A 6: as written; a tie at that cell's scope (loopback, one session at a time, a 19-byte frame).
quinn's `refuse`/`ignore`/`remote_address` and RFC 4291's sentence match their sources verbatim.

**For the owner, in plain words.** The new limit counts a session the moment its first packet arrives, before the server
knows the sender is real. A QUIC first packet can carry any return address, so someone who never connects can send a few
hundred kilobytes of such packets and the server, believing it is full, turns every real reader away for 30 seconds at a
time; with a clinic's address as the fake sender, only that clinic is turned away. QUIC has the standard answer built in:
when the server is getting busy, it asks an unknown sender to prove its address with one extra round trip (a "retry")
before giving it a place. Normal dials stay as fast as today; only a busy server asks for the proof. The fix row builds
that, with a test that fails today. The rest of the work holds: the limit costs an admitted session nothing measurable,
the tests catch the mutations tried, and the numbers 1024 and 64 stay labelled guesses.
## Resume

Done. Next: ENDPOINT-ADMISSION-FIX (appended), then its review. The probe to turn into the failing test: probe.rs here.
