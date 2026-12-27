state: done
started: 2026-12-27 00:46 UTC
heartbeat: 2026-12-27 00:57 UTC
by: Yi7zSsY4
outputs: ready to merge: claude/admission-crowded-by-sessions, 886b3b60c, PR 1029

## Plan

Decided: review `claude/admission-crowded-by-sessions` d9cc37c2d..886b3b60c (the fix row's commits) blind, against the fix brief's plan.
1. Diff: no change under `server/src` outside test code and `crowded()`'s doc comment (`git diff --stat`, then read).
2. Rerun the three new tests and the admission suites (server tests by hand; the gate needs the WASM client the container lacks).
3. Redo the mutants with my own script (M3, M7, M8 at least), each new test seen failing under its mutant.
4. Evidence file §2026-12-26 names the tests; WIRE pointer resolves; comment budget and line-doc size on the merge onto gather 13.
5. Simpler form looked for (the probe test's length, sleeps <= 500 ms).
Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-27 00:55 UTC: 19 admission tests green; mutants M3 M7 M8 killed by their new tests, M9 survives (mutants.log); next: 5 reruns, comment budget, line-doc size on merge onto gather 13, result
2026-12-27 00:47 UTC: diff read d9cc37c2d..886b3b60c: tests and one doc comment only; next: cargo test --release --lib the admission tests, then mutants M3 M7 M8 (and M1-M6) by my own script in docs/queue/ADMISSION-CROWDED-BY-SESSIONS-FIX-REVIEW/
2026-12-27 00:46 UTC: claimed. Next: the brief.

## Result

Ready to merge: claude/admission-crowded-by-sessions, 886b3b60c (PR 1029). No blocker, no minor.
Diff d9cc37c2d..886b3b60c read: three tests, one doc comment (`crowded()` points to docs/WIRE.md §How many sessions a server admits, which resolves), the evidence file and the line doc; no product logic changed in `admission.rs` or `server.rs`.
Reran (measured, this container, release build): the 19 admission tests green; the three new ones 5 more times, green each time.
Mutants redone with my own script (`mutants.sh`, `mutants.log`): M3 (no mark after the raw handshake) killed by `raw_quic_sessions_count_as_established`; M7 (`Drop` keeps the established count) killed by the probe test and the unit test; M8 (once-only guard removed) killed by the unit test. M9 (mark moved after the origin check) survives, as expected: not a defect, the origin-refused sessions then never count.
Brief checks: no sleep over 500 ms; evidence §2026-12-26 names the tests; comment budget ok; line docs within 12 288 bytes on the merge onto `claude/release-gather-13`. Simpler form: none found, each test is the shortest that holds its claim.
Gate: `scripts/gate.sh --quick --no-browser --brief` stops at its prerequisite (no WASM client in the container, `gate.log`); server tests run by hand as above. CI did not run. Line doc not touched: the branch is the fix row's.
Fixtures: loopback server tests with the wtransport and quinn test clients; behaviour only, no time quoted.
For the owner, in plain words: the server now counts only sessions that really answered toward one address's limit. The fix's new tests check that a finished session stops counting, that a session counted twice is not, and that the native connection counts too. I broke each of those on purpose and the tests caught it, so the change is ready for the next release gather.
