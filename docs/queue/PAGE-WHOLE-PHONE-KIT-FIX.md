state: done
started: 2026-12-26 17:06 UTC
heartbeat: 2026-12-26 17:12 UTC
by: BGd1wbFV
outputs: claude/page-whole-phone-kit, eebbe38fc, PR 1000

## Resume

2026-12-26 17:08 UTC: tests ea6371ea4, workflow assert + protocol name + line doc eebbe38fc pushed; next: gate (scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/PAGE-WHOLE-PHONE-KIT-FIX/gate.log), line-doc size on merged scratch tree, then done
2026-12-26 17:07 UTC: tests for B1's five survivors pushed (ea6371ea4), each killed by its mutant; next m1 (protocol names proof.py), m4 (workflow asserts mutants void), m2/m3 answered
2026-12-26 17:06 UTC: claimed. Next: the brief.

## Result

Done. B1 closed with tests only on `claude/page-whole-phone-kit` (`ea6371ea4` tests, `eebbe38fc` the rest), PR 1000; `visits.py` unchanged.
Measured (container, unit tests, no device): `visits_test.py` goes from 10 tests to 16, all passing. Each of B1's five mutants, applied to `visits.py`, fails exactly its own new test:
(i) line 1's wanted session made `False`; (ii) `carried != native` dropped; (iii) `not relay_port` dropped; (iv) "not exact" dropped; (v) a killed visit's `void = proof(...)`.
The new `Rows` tests drive `rows()` on a written visit directory (emulator flag, one sampled pid, an `am_kill` line). There is a control row (exact, counted), so the inexact and killed tests differ from it only in what they break.
m1 closed: the protocol now names `visits.py`. m4 closed: the workflow fails unless every mutant visit is void (checked here on rows faked both ways; it has not run on CI).
m2: we keep "session opened" as it is. An extra logged session can only void a visit, never count one, so it biases toward voids; renaming it would be a server change for no gain to the proof.
m3: nothing to do here. No arm counts a `ws` session, and line 1 already voids any visit that has one (`test_the_pages_websocket_fallback_voids_chrome`).
Gate: `--parts lab --no-browser` OK. The product part could not run because `client/transport/wasm/pkg` is missing and `wasm-pack` is not in this container (not installed, per the procedure). CI was not read. The line docs fit after a scratch merge onto `claude/page-whole-android`. The comment budget flags only `lab/viewer-shell/serve.sh`, which was already over before this change.
Fixtures: synthetic visit directories in the tests. No new emulator or phone run.
Plain words: the checks that decide whether a test visit really used the path it claims are now each pinned by a test that breaks when the check breaks. The phone run can trust that a wrong visit gets thrown out.
