state: done
started: 2026-12-24 09:18 UTC
heartbeat: 2026-12-24 10:09 UTC
by: 5yfofWhJ
outputs: claude/native-shared-switch-parts, b0aea33ac, PR 788

## Resume

2026-12-24 10:07 UTC: 11:45 UTC: gaps-runs.tsv (ledger 3922df16c): longest wait after the 2nd handshake 31-430 ms before, 4/36 over 300 ms = the 4 failures; 9-46 ms after, 0/36. Next: 3 mutants of redial.rs against the test, commit the assertion messages, §7.3, line doc, PR 788.
2026-12-24 09:53 UTC: 11:15 UTC: twins rounds 1-8 committed (before 1/16 failed the native silence test, second silence 1.4 s after conn=1's handshake mid-transfer; after 0/16). Running gaps (18 rounds, two suites of one arm at once, the test's longest wait between media rows after conn=1 handshake): runs.py <scratch> gaps gaps-runs.tsv with both builds patched by gap.py. Next: mutate, §7.3, line doc, PR 788.
2026-12-24 09:46 UTC: 10:45 UTC: suite-runs.tsv (ledger 527f145f2): 0 failures in 72 runs, both arms, alone and before-with-after at once (REASK saw 9 of 18 at once). Running twins (two suites of one arm at once, 12 rounds each, where before failed 2 of 6 ad hoc): runs.py <scratch> twins twins-runs.tsv. Next: mutate, §7.3, line doc, PR 788.
2026-12-24 09:36 UTC: 10:20 UTC: suite rounds running (runs.py suite suite-runs.tsv in the ledger tree docs/queue/SWITCH-CLIENT-LOADED-SILENCE; rows land as they go). Next: commit tsv, mutate the client against the test (quiet armed while dialling; heard not reset on Up), §7.3, line doc, PR 788.
2026-12-24 09:26 UTC: 10:05 UTC: cpu-runs.tsv (ledger e870f1991): the test alone beside 4 busy loops passes 10/10 both arms, ~55-65k host UDP receive drops a run before vs 670-1020 after. Running 18 suite rounds alone+paired: cd docs/queue/SWITCH-CLIENT-LOADED-SILENCE; python3 -I runs.py <scratch with before.bin=49d5e43e4+log.patch, after.bin=6eabff2de+log.patch> suite suite-runs.tsv. Next: commit tsv, mutate the test, §7, line doc, PR 788.
2026-12-24 09:24 UTC: 09:50 UTC: cause located in rows (diag assert): the second silence comes 1.2-2 s after conn=1's handshake, mid-transfer with frames in flight, not while dialling; 2 of 6 paired suites fail at 49d5e43e4 (before the slow-link relay's reader thread), 0 of 8 at 6eabff2de. Next: RcvbufErrors per run of the test alone under CPU load, before/after interleaved; then 18 rounds alone+paired; §7; line doc.
2026-12-24 09:18 UTC: claimed. Next: the brief.

## Result

Cause, the fixture (*measured*): the failing runs' rows show the second silence 1.2–2.0 s after the new connection's handshake, mid-transfer with frames in flight, the path back; not while dialling (the client arms its silence only with a session open). The dark relay is the slow-link relay, whose server socket overflowed on the test's busy runtime thread; quinn's recovery then left a read gap past 300 ms, which the rule rightly counts. Already fixed by SWITCH-CLIENT-SLOW-LINK-DROPS (`778ede970`, `6eabff2de`); the test and client are unchanged and check what they checked.
Before `49d5e43e4` / after `6eabff2de`, seeded interleave (20261224), one cloud container (4 CPUs, debug, loopback): two suites of one arm at once, 18 rounds: the test's longest wait after the second handshake 31–430 ms (median 213) / 9–46 ms (median 22); over 300 ms and failed 4 of 36 (the same 4) / 0 of 36. Twins 8 rounds: 1/16 / 0/16. Whole suite alone and before-with-after at once, 18 rounds: 0/36 / 0/36 (REASK-FLAKE saw 9/18 at once: load varies by container; the gap is the steadier reading). Alone beside 4 busy loops: 0/10 both, kernel UDP RcvbufErrors 55–65k / 0.7–1.0k a run.
Mutated: silence armed while dialling, a new session not restarting it, a silence dialling nothing: each fails the test 3/3 (6, 6, 0 changes).
`the_native_reconnect_is_answered_what_it_owed`: 0 failures in 88 suites after and 52 before, message not caught; its assertions and the silence test's now print the run's rows (`514a913b5`).
Gate: `cargo test -p switch-client` stays out of `scripts/gate.sh` while `a_frame_slower_than_the_silence_is_no_change` fails about 1 suite in 44 (2 of 88 after, cause open per SLOW-LINK-DROPS, a lab flake no reader pays for: no row).
Docs: `shared-switch-parts.md` §7.3, line doc. Raw rows `docs/queue/SWITCH-CLIENT-LOADED-SILENCE/` (ledger `f99f44b26`). Local gate stops at the WASM prerequisite; comment budget, line-doc size, link check run by hand (link check's 3 unresolved predate this). The test suites left ~100 MB a run in /tmp/switch-client-* and filled the disk once (twins rounds 9–10 not counted).
For the owner: a lab test of the native client sometimes saw two network silences where there was one. The second was the test's own stand-in network losing packets while the computer was busy, already fixed this morning; the client's rule was right. Nothing in the product changed; no decision asked.

Correction (SWITCH-CLIENT-RECONNECT-SILENCE, 2026-12-24): the times written inside the Resume lines above (09:50-11:45 UTC) are wrong; each line's leading time, set by ledger.py, and the commits' times are right.
