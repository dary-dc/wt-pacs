state: started
started: 2026-12-26 10:03 UTC
heartbeat: 2026-12-26 10:03 UTC
by: qRSLYaEF
outputs: (none yet)

## Plan

Review of `claude/native-client-long-read` c5908dd32 (PR 932) against NATIVE-CLIENT-LONG-READ's brief and §Reviews (code).
1. The claim rerun: `a_quiet_session_outlives_the_idle_timeout` passes on c5908dd32, fails on c86961e9b (TimedOut).
2. The mutants redone: KEEP_ALIVE line out; KEEP_ALIVE set at or above the 30 s idle (expect fail); test's quiet below idle (expect the test to stop showing anything).
3. The quinn quotes rechecked verbatim in quinn-proto 0.11.19 from the cargo registry; the 30 s defaults and Chromium's 15 s rechecked against their sources in the repo.
4. Nothing outside the brief changed: each of the 7 files' hunks read; `view.rs` and the two evidence corrections justified.
5. The simpler form looked for (constant vs. config, test cost 35 s in the suite).
6. Gate on the branch (`scripts/gate.sh --brief`), and the line-doc size step on a scratch merge into `claude/release-v0`.
Ends "ready to merge: branch, commit" or fix rows; not merged.

## Resume

2026-12-26 10:03 UTC: claimed. Next: the brief.

## Result
