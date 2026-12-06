state: done
started: 2026-12-06 03:41 UTC
heartbeat: 2026-12-06 04:19 UTC
by: 8VH9SzaQ
outputs: claude/endpoint-admission 6e888d1be (fe4ca1266 failing test, 91ef4e369 fix, 3064e4358 IPv6 case, fff2c65f2 WIRE.md, 2e119a6b4 logging, lab cell, 6e888d1be docs); **no PR**: the draft PR into claude/release-2026-12-07 is still owed, title and body in docs/queue/ENDPOINT-ADMISSION/pr-body.md (§Fix added); not merged
## Result

1. **B1 closed.** Past half of either bound (`Admission::crowded`, in all or from the dial's client key), an `Incoming` whose address quinn has not validated is answered with `Incoming::retry` and takes no place; the retried Initial is validated, then admitted or refused as before. quinn 0.11.11, verbatim: `retry` "Respond with a retry packet, requiring the client to retry with address validation"; "If `self.remote_address_validated()` is false, `self.may_retry()` is guaranteed to be true."; `ServerConfig::with_crypto` "Uses a randomized handshake token key" (nothing to configure). RFC 9000 §8 and §8.1.2 re-read at the source.
2. **Test first**: `silent_initials_do_not_lock_out_an_honest_dial` (the review's probe, idle 10 s, four relays on 127.0.0.10-13) fails on `680dd09d0` with CONNECTION_REFUSED, passes on the fix. Seven mutants killed (no retry; retry a validated dial; threshold at the bound; `>=`->`>` twice; `||`->`&&`; crowded keyed by raw address, killed after adding the IPv6 case).
3. `the_half_rtt_flight_...` now sets a per-address bound of 160: its 40 relayed dials each hold a session to the idle timeout, so from the 33rd the server was crowded and its relay could not parse the Retry. A test artefact, not a product change.
4. **M1**: the server's filter pins `series_server=info`, so `debug` can never show. A refusal now only reaches a proved address (each costs its sender a round trip), so it stays `info`; a retry logs nothing. **M2, M3**: `docs/WIRE.md`.
5. *Measured*, loopback, release builds, 20 interleaved quadruples x 40 cold opens, `us_cine_smoke` frame 0 (19 B), 4 vCPUs, load < 1: open parent 2.2 / tip 2.1 / tip crowded (`--max-sessions 1`) 2.4 / parent again 2.1 ms; first byte 2.5/2.5/2.7/2.5. Unloaded: paired median 0.0, tip slower in 4/20, A/A 6/20: **a tie**. Crowded: +0.2 ms, slower in 17/20. A UDP relay saw 3 Retry packets for 3 dials crowded, 0 at the defaults. Host not saturated.
6. *Measured*, headless Chromium 158, debug build, `probe.cjs` at one place an address (every dial crowded): opens through the Retry; past the bound the same "Opening handshake failed.".
7. Server suites 159+7+1, telemetry 162+7+1, lab-levers 166+7+1; `scripts/gate.sh --quick` GATE OK on `6e888d1be` (57 steps, 24 named skips; docker rebuild not run). Rows: `lab/admission/results-2026-12-06-fix/`.
8. **Not done**: the draft PR. This session's permission classifier refused `gh api` POST pulls, and no create-pull-request tool is offered; not worked around. The coordinator or the owner opens it from pr-body.md.

Not measured: a real link, spoofed sources (relays stand in), a flood of Initials.

**For the owner, in plain words.** The limit on sessions counted a newcomer from its very first packet, and a first packet can carry a fake return address, so someone could fill the server with fakes and lock real readers out for 30 s at a time. Now, once the server is half full, a newcomer it does not know is asked to prove its address: the server sends a small "retry" packet with a token, and only a client that really receives it can come back with it. A fake sender never sees the token, so fakes can take at most half the places, and real readers still get in. A server that is not busy behaves as before. A busy one costs a new reader one extra network round trip: 0.2 ms on this machine, about one ping on a real link. Chrome handled the retry without any change in the page.
## Resume

Done 2026-12-06 04:19 UTC. Nothing to resume. Owed: the draft PR from pr-body.md. Next: ENDPOINT-ADMISSION-FIX-REVIEW.
