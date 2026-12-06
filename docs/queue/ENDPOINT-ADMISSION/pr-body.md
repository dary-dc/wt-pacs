Title: The admission bound: sessions in all and per address, refused before the handshake
Head: claude/endpoint-admission. Base: claude/release-2026-12-07. Draft.

A bound on the sessions one server holds open: 1024 in all and 64 from one client address (an IPv6 one counted by its /64), over WebTransport and the WebSocket alike. A dial past it is refused before the server spends a handshake on it: QUIC's `Incoming::refuse` (a `CONNECTION_REFUSED` close built from the Initial keys), a WebSocket's TCP closed before TLS. Flags `--max-sessions`, `--max-sessions-per-address`. **Both numbers are guesses**, labelled so in `docs/defaults.md`.

Not merged: for the owner's release. Its review is queue row ENDPOINT-ADMISSION-REVIEW.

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
