state: done
started: 2026-12-21 22:31 UTC
heartbeat: 2026-12-21 22:44 UTC
by: eJXUdWyB
outputs: claude/app-shell-probe dfb169a61 349dd3fed, PR 584 (not merged); ledger 55cc2a7cf

## Resume

2026-12-21 22:41 UTC: B1, m3, n1 in LOCAL-LINK-PROBE.md §Protocol restated (ledger 55cc2a7cf); m1, m2, m4, n2, n3 on claude/app-shell-probe dfb169a61, smoke green, 3 mutants caught; next: Android build and unit tests (README §Build), line doc, PR 584 body, done
2026-12-21 22:31 UTC: claimed; findings and the study's script read; bands at 130 frames recomputed (224.1/360.8/113.7 slow, 27.3/38.5/10.3 fast); next: m1-m4, n2, n3 on claude/app-shell-probe, then the dated protocol section in LOCAL-LINK-PROBE.md
2026-12-21 22:31 UTC: claimed. Next: the brief.

## Result

Done 2026-12-21: LOCAL-LINK-PROBE-REVIEW's findings closed on `claude/app-shell-probe` (dfb169a61, 349dd3fed, PR 584, not merged) and in `docs/queue/LOCAL-LINK-PROBE.md` (ledger 55cc2a7cf). Nothing run on a phone; the study unchanged.
B1: §Protocol restated, dated 22:40 UTC, before any run: the fill stays 130 frames of 262 144 B; its bands (theory) from the study's own script at `dab24ea08`, `links(130*262144, 130, end)`: WebSocket 27.3-224.1, scheme 38.5-360.8, reply proxy 10.3-113.7 ms (were 189.5 / 246.3 / 73.6 slow at 16 frames); frame bands unchanged (6.54 / 2.78 / 0.87, busy 10.87).
m3: frame verdicts allow half the median clock bracket (refuted only when median − b/2 is over the slow end; within b/2, undecided); the summary now keeps `clockBracketMedianMs`.
m1: the smoke has a stand-in `probeApp` on a clock an hour ahead stamping each stand-in frame; every stamped frame must map to −1 ms..1 s. m2: a visit takes its link's stamps first and closes the link in `finally`; the stand-in leaves a minute-old stamp per link. m4: the shared buffer is asked only when `crossOriginIsolated`. n1: the plan's ask now five words (in place, dated). n2: README names the protocol's path. n3: `WEB_MESSAGE_PORT_POST_MESSAGE` added to the port's features.
Checked (measured, cloud, function only: 4-core host, HeadlessChrome, stand-ins, no phone): both APKs build (JDK 21, Gradle 8.14.3, android-37.0, build-tools 35.0.0) and 8 unit tests pass; smoke exit 0; mutants caught by the smoke: the offset's sign flipped, the offset dropped, the start-take removed. Not covered by a test: m4's gate (every smoke load is isolated) and the `finally` close; n3 only built. Comment budget ok. `gate.sh --quick` stops at the missing WASM build, as on the earlier rows (`LOCAL-LINK-PROBE-FIX/gate.log`).
Next: LOCAL-LINK-PROBE-FIX-REVIEW (blind), then the phone run.
Owner, in plain words: the pass/fail numbers for the big 34 MB transfer were too strict because they came from a study that sends it as 16 pieces while the test app sends 130; they are now recomputed by the study's own script for 130 pieces and written down before any run. The app-to-page clock correction is now tested, a timed-out step can no longer spoil the next one, and the rule no longer declares a result when the clock uncertainty could flip it. No decision asked.
