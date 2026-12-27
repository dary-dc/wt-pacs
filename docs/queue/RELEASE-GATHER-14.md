state: done
started: 2026-12-27 00:59 UTC
heartbeat: 2026-12-27 01:46 UTC
by: C6haxano
outputs: claude/release-gather-14, c955fdc5c, PR 1044

## Resume

2026-12-27 01:40 UTC: 2026-12-27 01:41 UTC: container restarted, state intact; CI run 52037761203 on c955fdc5c: parts, deploy, native, lab green, product running; next: its conclusion, then ledger.py done with the scratchpad result
2026-12-27 01:35 UTC: 2026-12-27 02:20 UTC: waiting on CI run 52037761203 (gate, PR 1044); result drafted; next: read its jobs, then ledger.py done
2026-12-27 01:25 UTC: 2026-12-27 02:05 UTC: tip c955fdc5c pushed (release line doc), merges cleanly onto claude/release-v0 with every line doc in size; next: read CI's run on PR 1044 by number, then done
2026-12-27 01:24 UTC: 2026-12-27 01:55 UTC: draft PR 1044 open at 958fcb3a2; next: coordination line doc on the branch, CI run read by number, result
2026-12-27 01:23 UTC: 2026-12-27 01:50 UTC: 958fcb3a2 pushed (line docs trimmed, minors closed); gate stops at prerequisites (no WASM); next: draft PR into claude/release-v0, read CI by run number, result
2026-12-27 01:22 UTC: 2026-12-27 01:35 UTC: on 2f8743772 server tests (with/without telemetry), receiver, 32 of 35 Node suites green (3 TS suites need a build), every review mutant killed as reviewed (docs/queue/RELEASE-GATHER-14/mutants.md); no defect skips left; next: minors in place, client.md trim, gate, PR
2026-12-27 01:01 UTC: 2026-12-27 01:12 UTC: seven merges pushed on claude/release-gather-14 2f8743772 (conflicts: transport.md x2, client.md x2, downloader.test.mjs suite line); next: cargo tests, node client tests, mutants per review, minors, line-doc size, PR
2026-12-27 00:59 UTC: claimed. Next: the brief.

## Result

Done. Draft PR 1044 (`claude/release-gather-14` at `c955fdc5c`, into `claude/release-v0`, on gather 13's `f85ee6319`). Not merged; merge it after 999. It replaces 1026, 1029, 1030, 1034, 1037 (with 1032), 1036 (with 1035) and 998, and brings in the hunts' tests-only 1020 and 1025 through their fixes.
Merged `--no-ff` at the commits their last reviews named: 1026 `881427310`, 1029 `886b3b60c` (its fix review passed), 1030 `ae7a0090e`, 1034 `48fbc4c1e`, 1037 `cd98efd2e`, 1036 `4abf36d05`, 998 `453d084cb`. None was left out. No defect test is still skipped.
Conflicts were only the ones the brief expected: in `downloader.test.mjs` (1034's and 1037's tests kept side by side, with one closing line listing both) and dated lines in the `transport.md` and `client.md` line docs. No default and no result changed.
Mutants (measured, cloud container): each review's mutants were redone on the joined tree, and each fails the test its review names. 1029: M3, M7, M8 (M9 survives, as reviewed). 1026: three. 1037: three. 1034: four. Logs are in `docs/queue/RELEASE-GATHER-14/`.
Checks (measured, cloud container): `series-server` with and without `telemetry` (218 pass, 4 IPv6 ignored), the receiver's 58 tests, `visit_devices_test.py`, 32 of the gate's 35 Node suites (the 3 TS suites need the gate's build step), comment budget, and every line doc within 12 288 bytes on a scratch merge onto `claude/release-v0`. `gate.sh` stops at its prerequisite (no WASM client). CI green on `c955fdc5c`: run 52037761203 (gate product, native and lab, deploy, parts, gate-passed).
Minors: six closed in place (line docs' size and a ledger name, `patch_crate.sh` order, the lower median, `handoff.rs` wording). The rest, test gaps and theory, are answered one line each in the PR body. 1034's m1 and m2 are left to CHANGE-DURING-RESUME-DIAL.
Fixtures and limits: loopback server tests and Node stand-ins only. They show behaviour, not time, and nothing was run on a phone.
For the owner, in plain words: this one PR carries every fix the two defect hunts found, each already reviewed, plus the held-ACK fix. The page stops leaving extra connections open. A full-quality picture whose decoder breaks gets an answer instead of waiting forever. The status line recovers after graphics are lost and come back. On the server, one reader can no longer pile up unsent frames, and only real sessions count toward an address's limit. I broke each fix on purpose on the joined code, and its test still caught it.
