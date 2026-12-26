state: done
started: 2026-12-26 16:26 UTC
heartbeat: 2026-12-26 16:44 UTC
by: 4Z9PEeLH
outputs: review of claude/release-gather-13 af62f4ee5, PR 999: not ready, B1; findings af0c9fe28; fix row RELEASE-GATHER-13-FIX appended

## Plan

Decided by the brief: blind review of PR 999 (`claude/release-gather-13` at `af62f4ee5`) on 994's `e26bc7383`; no merge, no new run.
1. History: first parent chain from `e26bc7383`; each `--no-ff` merge's second parent is the commit named (979 `10d57a15f`, 992 `db9ba4fe2`, 991 `89ff64769`, 986 `1a96ec486`, 987 `1e09c1d15`, 917 `dc9d70a05`); the revert's revert inverts `9cd068210` exactly.
2. 979 wholly back: diff the tip against `10d57a15f` on 979's own files; every difference traced to another merged PR.
3. Conflict resolutions read against `git merge-tree`: no default and no result changed.
4. Non-merge commits (minors, §7 line) read whole; nothing outside the brief (no 959, no clean-ups-of-three).
5. Reruns: cargo tests, client unit tests, budget, line-doc size; both mutants redone; CI run read on `af62f4ee5`.
Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-26 16:37 UTC: 17:15 UTC: flake placed: 'a refused re-dial reads once' fails under load at af62f4ee5 (6/68), 4b6117f10 (2/24), 979's 10d57a15f (1/24), never at e26bc7383 (0/68) or release-v0 (0/20); cause (theory): 979's resume skips the await when redialMs (1 ms in the test) has passed, so the next dial runs before the unawaited transport-file read lands. Running: same load, tip vs tip with the await kept. Next: cargo tests, mutants, findings
2026-12-26 16:31 UTC: 17:00 UTC: left-outs absent, PR heads = named commits, CI 51972206087 green. downloader.test.mjs flaky under load at af62f4ee5: 'a refused re-dial reads once and dials the new pair' failed 4 of 32 (16 parallel). Next: same load interleaved on e26bc7383 and each PR head to place it
2026-12-26 16:28 UTC: 16:45 UTC: merges read: conflicts only in the files merge-tree names, union resolutions, 992's G=8 checks kept with 994's answerAll; minors commit read (988 m3 m5 numbers match its findings). Next: left-outs, PR heads, reruns, mutants, CI
2026-12-26 16:27 UTC: 16:35 UTC: history read: second parents are the six named commits; b432d74fc inverts 9cd068210 (one file differs only by e26bc7383's restore); 979's own files traced vs 10d57a15f. Next: conflict resolutions, minors commit, reruns, mutants, CI
2026-12-26 16:26 UTC: claimed. Next: the brief.

## Result

Done, blind, one blocker. PR 999 (`claude/release-gather-13` at `af62f4ee5`, draft into `claude/release-v0`) reviewed; not merged, not ready.
History as the brief asks: each merge's second parent is its named commit (979 `10d57a15f`, 992 `db9ba4fe2`, 991 `89ff64769`, 986 `1a96ec486`, 987 `1e09c1d15`, 917 `dc9d70a05`), each PR's head too.
979 wholly back: against `10d57a15f`, every line 979 adds is in the tip or traced (budget trim, #921's removed key, minors, line docs); the other differences are #921's and #924's.
Conflicts only where merge-tree names them; every side's lines kept, no default or result changed. Minors' two numbers match SERVER-CPUS-BY-LOAD-REVIEW m3 and m5. Nothing of 959 or clean-ups-of-three in the tree.
Reruns (measured, 4-core cloud container): cargo tests (native-client, series-server with and without telemetry), the 30 client tests, budget, line-doc sizes pass; both mutants fail 2 checks each. CI run 51972206087 green on `af62f4ee5`. TS contract suites not run here (no npm install).
B1 (measured): "a refused re-dial reads once and dials the new pair" fails at random since 979: 14 of 124 suite runs under load at the tip, 1 of 7 one at a time; 0 of 44 at `e26bc7383`; 0 of 48 with `resume`'s `if (wait > 0)` guard off, interleaved. Cause (theory): the test's 1 ms `redialMs` lets the next dial start before the unawaited transport-file read lands; product behaviour unchanged.
Fix row RELEASE-GATHER-13-FIX and its review appended. Findings: docs/queue/RELEASE-GATHER-13-REVIEW/findings.md (af0c9fe28).
For the owner: the batch holds exactly the six reviewed changes, joined without changing any setting or measured number, and the held-back reconnect change is fully back. One of its tests passes or fails depending on how busy the machine is, so CI could go red for no real fault; a small fix row is queued, and the batch is ready once its review passes.
