# ADMISSION-CROWDED-BY-SESSIONS-REVIEW: findings

Blind review of `claude/admission-crowded-by-sessions` `d9cc37c2d` against its base `98d3f47c7` (`claude/defect-hunt-server-2`),
2026-12-26, by a session that wrote none of it. Fixtures: the server's loopback tests in one cloud container (release build);
127.0.0.x relays stand in for forged sources. Behaviour only, no time is quoted. *Not measured* on any network.

## Claims rerun (measured, this container)

* The eight `admission.rs` unit tests: 8/8 green.
* `dials_that_never_answer_do_not_bound_one_address` (un-ignored) and `silent_dials_past_half_the_bound_are_retried_and_leave_the_rest_to_readers`: 3/3 runs green each.
* `crowded()` is unchanged in code (it still counts `in_all` and the client's places); only its doc comment changed.

## Mutants redone (`mutants.sh`, rows in `mutants.log`; test set: the admission unit tests and the six admission server tests)

| Mutant | Killed by |
|---|---|
| M1 `crowded()` on established places | 4 tests, the new server test among them |
| M2 `admit` on every place | 2 (the new unit test, the un-ignored server test) |
| M3 no mark after the raw QUIC handshake | **survives** (the author said so) |
| M4 no mark after the WebTransport CONNECT | 1 |
| M5 no mark at a direct WebSocket's admission | 1 |
| M6 no mark at a named reader's admission | 1 |
| M7 `Drop` does not give back `established` | **survives** |
| M8 the once-only guard in `established()` removed | survives (no caller marks twice) |

## A place given back on every path (read, then probed)

Read: the `Admitted` is moved into the session's task in `serve` and is dropped when that task returns, on every path:
`incoming.accept()` failed, the handshake failed (before the mark), the origin refused (after the mark), the session
ended or errored, and the lab lever's hold; `Drop` takes back `in_all`, the client's count and, once marked, `established`.
WebSocket: the place moves into its task the same way. So the code gives every place back.

Probe (`probe.rs`, a server test): with 8 places and 2 an address, two sessions refused for their origin and two closed by
the reader, then three sessions from one address. Passes on `d9cc37c2d`; fails under M7 ("session 2 from one address was
refused after four ended: CONNECTION_REFUSED"). Not kept on the branch: a review does not push to it.

## Findings

* **B1 (blocker): the new counter's give-back has no test.** M7 passes every test of the branch. Its regression is the
  defect this row fixes made permanent: each ended session would stay counted, and after `max_sessions / 2` sessions had
  ever been established one address would be bounded for the server's life. Fix: keep `probe.rs` as a named test.
* **m1: M3 survives**, the raw QUIC mark has no test (the result says so). The fix row may cover it if a raw-QUIC
  variant of an existing test is a few lines; otherwise it stays a known gap.
* **m2: M8 survives**: no caller marks a place twice, so the guard is untested. It is kept: without it a second call
  would count one place twice and `Drop` would leak one. A one-line test in the fix row (mark twice, drop, the count is
  back to zero) is enough.
* **m3: `crowded()`'s doc comment lost its pointer** to `docs/WIRE.md` §How many sessions a server admits; the reason it
  now carries is that section's. Wording only.

Nothing outside the brief changed (`admission.rs`, the marking calls in `server.rs` and `websocket.rs`, their tests, and the
four docs the brief names). The simpler form looked for: a bool on the place and one counter is the least that tells an
established place from one that is not; none simpler found.

Gate: `scripts/gate.sh --quick --no-browser --brief` stops at its prerequisite, the missing WASM client (`gate.log`), as
for the author. The server's steps run by hand: `server-steps.log`. CI did not run on PR 1029.

Not ready to merge: B1 first. Fix row ADMISSION-CROWDED-BY-SESSIONS-FIX and its review appended.
