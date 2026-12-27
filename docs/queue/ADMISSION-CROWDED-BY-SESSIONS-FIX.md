state: done
started: 2026-12-27 00:24 UTC
heartbeat: 2026-12-27 00:45 UTC
by: jcPu3SNp
outputs: claude/admission-crowded-by-sessions, 886b3b60c, PR 1029

## Resume

2026-12-27 00:45 UTC: 2026-12-27 00:45 UTC: server steps green by hand (gate stops at the missing WASM client), line doc trimmed, branch at 886b3b60c; next: PR 1029 body, done
2026-12-27 00:41 UTC: 2026-12-27 00:41 UTC: mutants M1-M8 all killed (mutants.log), evidence at c592ef5f9; next: line doc, gate, PR 1029 body, done
2026-12-27 00:27 UTC: 2026-12-27 00:27 UTC: three tests and the crowded() pointer pushed (e0b2949fd); next: mutants M3 M7 M8 (copy of the review's mutants.sh), evidence file §2026-12-26, gate
2026-12-27 00:24 UTC: claimed. Next: the brief.

## Result

Done on `claude/admission-crowded-by-sessions` at `886b3b60c`, PR 1029 (draft, into `claude/release-gather-13`) updated; tests and one doc comment only, `admission.rs`'s logic unchanged.
B1: the review's probe kept as `an_established_place_is_given_back_however_its_session_ends` (origin refusals and closes give the established place back). m2: unit test `a_place_marked_established_twice_is_counted_once`. m1: `raw_quic_sessions_count_as_established` (16 raw sessions from one address under 32 places, the 17th refused). m3: `crowded()`'s doc comment points to `docs/WIRE.md` again.
Mutants (measured, this container; the review's `mutants.sh` with the two new server tests): M1–M8 all killed; M7 by the probe test and the unit test, M8 by the unit test, M3 by the raw test (`docs/queue/ADMISSION-CROWDED-BY-SESSIONS-FIX/mutants.log`).
Fixtures: loopback server tests, the wtransport and quinn test clients, relays from 127.0.0.x for forged sources; behaviour only, no time quoted, nothing measured on a network. No fixed sleep over the probe's 500 ms.
`docs/transport/evidence/admission.md` §2026-12-26 names the tests and corrects its "no test of its own" in place.
Gate: `scripts/gate.sh --quick --no-browser --brief` stops at its prerequisite (no WASM client in the container, `gate.log`); comment budget, line-doc size (also on the merge onto gather 13), the series-server suites (default, telemetry, lab-levers) and the no-default-features check run by hand, green (`server-steps.log`). CI did not run.
For the owner, in plain words: the earlier fix made the server count only sessions that really answered toward the limit on one address. A review found nothing tested that a finished session stops being counted; had that broken, one address would slowly lock itself out for good. Tests now catch that, and the two other unchecked spots, so the fix is ready for its review.
