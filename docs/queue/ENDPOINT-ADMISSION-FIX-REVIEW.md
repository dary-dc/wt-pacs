state: done
started: 2026-12-06 04:26 UTC
heartbeat: 2026-12-06 04:29 UTC
by: Vm7Gyf6K
outputs: findings here and in PR 501's body (draft, claude/endpoint-admission into claude/release-2026-12-07, opened by this review: the fix's owed PR); full text docs/queue/ENDPOINT-ADMISSION-FIX-REVIEW/findings.md; nothing pushed to the branch; not merged (RELEASE-V0-GATHER carries it)
## Result

Read blind at `6e888d1be` against `680dd09d0`. **No blocker.**

1. **B1 closed**, *measured* (loopback, debug build, probe not committed): 8 silent Initials against 4 places, 2 held a place, 6 got a Retry (108 B, `0xf0`); then 2 honest dials opened, the third was refused (bound full). With the retry disabled all 3 honest dials were refused.
2. The new test fails without the fix (retry disabled: CONNECTION_REFUSED); a second mutant (the in-all half dropped from `crowded`) fails it and the unit test. Both killed.
3. M1 holds (a refusal needs a full bound, so it only reaches a validated address); M2 derived right (/56 = 256 /64s; 16 x 64 = 1024); M3 in WIRE.md.
4. The unloaded open a tie with its A/A: cell.tsv recomputed, open medians 2.2 / 2.1 / crowded 2.4 / A/A 2.1 ms, paired diffs 0.0 / 0.2 / 0.0, slower 4 / 17 / 6 of 20. Host not saturated.
5. Server suites on `6e888d1be`: 159+7+1, telemetry 162+7+1, lab-levers 166+7+1, all green; comment budget ok. Gate --quick not re-run (no wasm toolchain here; the fix's run is GATE OK).
6. Nothing else changed. Minors: m1 the PR body named the wrong logging commit (corrected in PR 501); m2 the line said a PR existed (now true); m3 a crowded server costs every new honest dial without a token one round trip from 32 sessions behind one NAT (*theory*).

Fixtures and limits: loopback only, relays standing in for spoofed sources, one 19-byte frame, debug build for the probe; no real link, no flood.

**For the owner, in plain words.** The fix holds. I sent eight fake first packets to a server with room for four sessions. The server took the first two. Once it was half full, it answered each of the other six with a "retry": a small packet that a fake sender never receives. Real readers then got the two places left. When I switched the retry off, every real reader was turned away, and the fix's new test failed. So the test really guards the fix. A server that is not busy opens a session exactly as fast as before. A busy one costs a new reader one extra round trip. The PR the fix owed is now open as draft 501, and the release gathering will carry it.
## Resume

Done 2026-12-06 04:29 UTC. Nothing to resume.
