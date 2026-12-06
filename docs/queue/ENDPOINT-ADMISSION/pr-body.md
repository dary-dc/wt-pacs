Title: The admission bound: sessions in all and per address, refused before the handshake
Head: claude/endpoint-admission. Base: claude/release-2026-12-07. Draft.

A bound on the sessions one server holds open: 1024 in all and 64 from one client address (an IPv6 one counted by its /64), over WebTransport and the WebSocket alike. A dial past it is refused before the server spends a handshake on it: QUIC's `Incoming::refuse` (a `CONNECTION_REFUSED` close built from the Initial keys), a WebSocket's TCP closed before TLS. Flags `--max-sessions`, `--max-sessions-per-address`. **Both numbers are guesses**, labelled so in `docs/defaults.md`.

Not merged: for the owner's release (RELEASE-V0-GATHER carries the branch). Reviewed by ENDPOINT-ADMISSION-REVIEW (one blocker, fixed below); the fix's review is ENDPOINT-ADMISSION-FIX-REVIEW.

## What changed

* `server/src/transport/admission.rs` (new): the counts, a place given back when a session's task ends.
* `server.rs`, `websocket.rs`: the check in both accept loops.
* Docs: `docs/WIRE.md` §How many sessions a server admits; `docs/defaults.md` two rows; `docs/glossary.md` *admission bound*; `docs/transport/transport-conclusions.md` §9 item 9 corrected in place; `docs/transport/design.md` a rule and an open line; `docs/transport/evidence/admission.md`.
* `lab/admission/`: the Chromium probe and the timed cell, with their rows. `lab/scripts/idle_session_cost.sh` lifts the per-address bound (it opens 200 sessions from loopback).

## Evidence (`docs/transport/evidence/admission.md`)

* Three unit tests, one end-to-end test on both carriers; ten mutants, each killed.
* Measured, headless Chromium 158, loopback: a page past the bound sees `WebTransportError` source `session`, "Opening handshake failed." in about 10 ms; a WebSocket closes 1006.
* Measured, loopback, release builds, 20 interleaved triples parent / tip / parent again, 40 cold opens each: session open 1.9 / 1.9 / 1.85 ms, first byte 2.2 ms all three: a tie within the A/A. Host not saturated; nothing claimed about a flood of dials or a real link.

## Checks

`scripts/gate.sh --quick` green on `680dd09d0` (57 steps, 20 named skips); the server's feature builds checked.

`scripts/gate.sh --quick` green on `6e888d1be` (57 steps, 24 named skips: the ingests compared, the viewer's cross-codec arm and Firefox, the web host's check); the decoders' docker rebuild not run.

## Fix added (ENDPOINT-ADMISSION-FIX, 2026-12-06)

The review's B1: a place was taken at a dial's first Initial, before its address was proved, and held to the handshake's end (30 s for a silent dial), so Initials with spoofed sources could fill the bound and lock readers out. Now, **once half of either bound is taken, a dial whose address quinn has not validated is answered with `Incoming::retry`** ("Respond with a retry packet, requiring the client to retry with address validation") and takes no place; its retried Initial is validated, then admitted or refused as before. Initials from unproved addresses hold at most half the places. An uncrowded server keeps one round trip to a session.

* `fe4ca1266` a failing test (`silent_initials_do_not_lock_out_an_honest_dial`, from the review's probe): fails on `680dd09d0` with `CONNECTION_REFUSED`.
* `91ef4e369` the fix (`Admission::crowded`, the retry in the accept loop); `3064e4358` the crowded test's IPv6 case; `2e119a6b4` logging (M1): a refusal now only reaches a proved address and stays at `info`, a retry logs nothing (the server's filter pins `series_server=info`, so a `debug` line could never show).
* `fff2c65f2`, `6e888d1be` docs (M2, M3): `docs/WIRE.md` says where a place is held, the retry, and that no in-all bound stops a client with many /64s (a /56 holds 256); the evidence, the design rule, the line.
* Seven mutants, each killed. Server suites 159+7+1, `telemetry` 162+7+1, `lab-levers` 166+7+1.
* *Measured*, loopback, release builds, 20 interleaved quadruples parent `680dd09d0` / tip / tip crowded (`--max-sessions 1`) / parent again, 40 cold opens each: open 2.2 / 2.1 / 2.4 / 2.1 ms. An unloaded open is a tie with its A/A; a crowded open pays 0.2 ms on loopback (*theory*: one round trip more on a real link, only while crowded). Retry packets seen on the wire only when crowded.
* *Measured*, headless Chromium 158: opens through the Retry, and a page past the bound sees the same "Opening handshake failed.".
* `the_half_rtt_flight_fits_what_a_client_keeps_undecrypted` raises its per-address bound: its 40 relayed dials each hold a session to the idle timeout, so from the 33rd the server was crowded.

Not measured: a real link, spoofed sources (relays stand in), a flood, where the host saturates (not reached).
