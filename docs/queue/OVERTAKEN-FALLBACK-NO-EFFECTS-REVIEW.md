state: done
started: 2026-12-27 02:41 UTC
heartbeat: 2026-12-27 02:48 UTC
by: LbuRunfL
outputs: docs/queue/OVERTAKEN-FALLBACK-NO-EFFECTS-REVIEW/findings.md; ready to merge: claude/overtaken-fallback-no-effects, e7741e8b71 (PR 1051)

## Resume

2026-12-27 02:46 UTC: claimed; at e7741e8b71: suite green, test fails on 5002d55a3 (2 checks), mutants (line dropped; line after the flip) fail the same 2, all 30 client tests green; next: scratch merge onto claude/release-gather-13, gate --quick --brief, comment budget, findings, done
2026-12-27 02:41 UTC: claimed. Next: the brief.

## Result

Done, no blocker. Ready to merge: `claude/overtaken-fallback-no-effects`, `e7741e8b71` (PR 1051, into `claude/release-gather-13`, stacked on PR 1048).
Measured (cloud container, Node 22.24.0, the suite's stand-in transports and fake `navigator.connection`; behaviour and order only): the new test fails 2 checks on `5002d55a3` and passes at the fix; the worker's mutant (line dropped, the parent's file) and a second (line after the flip) both fail the same 2; all 30 client test files green on the branch and on a clean scratch merge onto `claude/release-gather-13`; comment budget ok; line doc 12 288 bytes.
Not run: `scripts/gate.sh --quick --brief` stops at its prerequisites (no WASM build here; `OVERTAKEN-FALLBACK-NO-EFFECTS-REVIEW/gate.log`); CI does not run on this PR.
Read: only `dialEither` changed; `dialOnce` closes the overtaken session; no simpler form than one line.
Minors (no fix row): m1, an overtaken first dial's landed fallback no longer remembers the host or probes (as the brief intends); m2, a dropped full stop in the line doc. `OVERTAKEN-FALLBACK-NO-EFFECTS-REVIEW/findings.md`.
For the owner: when the network changed while the viewer was falling back to the WebSocket, the late WebSocket answer used to make the viewer report it was on the WebSocket and try the WebSocket first next time, though that session was thrown away. Now a dial overtaken by a change touches nothing; the viewer stays on its usual WebTransport-first order. Checked by tests, not on a phone.
