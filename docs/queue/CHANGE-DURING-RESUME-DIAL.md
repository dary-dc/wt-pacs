state: done
started: 2026-12-27 00:56 UTC
heartbeat: 2026-12-27 01:05 UTC
by: 2DMLt8zo
outputs: claude/change-during-resume-dial, e1729cad9, PR 1043

## Resume

2026-12-27 01:03 UTC: f9a205651 pushed: overtake() form (b), new test (fails on 48fbc4c1e and mutant), ARCHITECTURE corrected; next: line doc, gate --brief, scratch merge onto release-gather-13, draft PR
2026-12-27 00:56 UTC: Branch claude/change-during-resume-dial pushed at 48fbc4c1e; next: overtake() in downloader.js (form a, then b), new test, mutant, ARCHITECTURE §Re-dial (m2), gate
2026-12-27 00:56 UTC: claimed. Next: the brief.

## Result

Done 12-27: `claude/change-during-resume-dial` `e1729cad9`, draft PR 1043 into `claude/release-gather-13` (a fast-forward of it).
Form (b): `retire`'s epoch end split out as `overtake()` (epoch, `dialling`, `networkMoved` cleared as a resume's start does); `networkChanged` calls it when a new network arrives and a resume holds no session. (a) reproduced red (`quic,quic,quic,quic,tcp`); (b) needs no flag; `retire` removed (one caller).
Measured (Node, stand-in transport; order only, no reader's time): new test, a silent session's resume dial hanging at a change to cellular: new network dialled within `redialMs` 50 ms, ask served, old session closed when it lands. Fails on `48fbc4c1e` and with the `overtake` call dropped (3 checks each); `networkMoved` reset dropped fails 8 switch checks; `dialling` kept crashes the suite. Downloader, consumer, cache suites green; comment budget ok.
m1 not fixed: no one-line form (epoch known in `dialOnce`, effects in `openSession`/`dialEither`). m2: ARCHITECTURE.md's sentence corrected in place.
Gate stops at prerequisites here (no WASM `pkg/`): `gate.log` beside this file; CI did not run. Line docs within cap on the merge.
For the owner, in plain words: when the page was already reconnecting after a silence and the phone moved to another network, it used to keep waiting for the old attempt (up to about five seconds) before trying the new network. Now it tries the new network straight away and shuts the old attempt when it finishes. A review row is next; nothing is asked of you.
