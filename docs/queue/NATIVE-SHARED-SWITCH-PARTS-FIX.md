state: done
started: 2026-12-24 06:12 UTC
heartbeat: 2026-12-24 07:29 UTC
by: RhsMXmoH
outputs: claude/native-shared-switch-parts, 14cbe3380, PR 788; gate run 51532858327

## Resume

2026-12-24 07:07 UTC: gate run 51531523719 red on check_links only (two switch-cases.md links, one ledger path); fixed at HEAD, pushed to both branches; waiting on its gate run, then done
2026-12-24 06:59 UTC: all fixes pushed (38a084411); fix rows SWITCH-CLIENT-REASK-FLAKE + review appended; waiting on CI gate on claude/release-native-shared-switch-parts for 38a084411, then ledger done
2026-12-24 06:58 UTC: B1/M1/M2/m1/n1 at 600789ff8; B2 (relay drops; fixed, 0/18 vs base 10/18) at eac1dd580; M3: pushed to claude/release-native-shared-switch-parts, gate run 51531413009 in progress; next: local gate log, line doc + size check on nearby-depth merge, done
2026-12-24 06:31 UTC: B1, M1, M2, m1, n1 done at 600789ff8; B2 cause being found (tip vs base interleaved in scratch worktrees); next M3, line doc, done
2026-12-24 06:21 UTC: B1, M1, M2, m1, n1 done at 600789ff8 (17/17 mutants killed, review tests pass); next: B2 (lab suite tip vs base interleaved, cause), M3 (push tip to claude/release-native-shared-switch-parts, read gate run), m2/n2 said why not, line doc, ledger done
2026-12-24 06:13 UTC: claimed; branch claude/native-shared-switch-parts at 1847dba7b; next: B1/M1/M2 in client/native/src/redial.rs (one tries count raised in dial, retry start to start, deadline as the browser's), then B2 (lab switch-client test tip vs base interleaved), M3 (push tip to a claude/release-* branch), m1
2026-12-24 06:12 UTC: claimed. Next: the brief.

## Result

Done on `claude/native-shared-switch-parts` at `14cbe3380` (PR 788, not merged); page `docs/native/evidence/shared-switch-parts.md` §6–§7.
B1, M1, M2 (`600789ff8`): one count in `redial.rs` `dial`: every dial made while an ask is owed spends a try. That covers a refusal, an accepted session that closes or stays silent, and a failed bind. A frame restarts the count, and once six are spent the next dial fails the owed asks. Tries start 1 s apart, start to start. The deadline doubles only when it ends a dial, up to 120 s, and is 5 s again once a session opens. `failures`' three resets and the bind's dead end are gone; there is no new flag. Tested: the review's two tests pass (silent sessions: 6 silence re-dials, then the ask is failed). 17 of 17 mutants were killed, including m1's three; `moved`'s reset was removed as not the browser's rule. The trial's cells were not rerun: every one of their dials succeeded on the OS's word, a path this change leaves alone.
B2 (`eac1dd580`): the cause is the test's relay, not the change. It slept 1 ms after each datagram and dropped hundreds at the kernel. Now it queues them and sends one each millisecond. Whole suite, 18 runs per arm, interleaved, one 4-CPU cloud container: slow-link test failed 10 at base `2f8e2b6ad`, 4 at `1847dba7b`, 0 fixed. Rows are in `docs/queue/NATIVE-SHARED-SWITCH-PARTS-FIX/lab-suite-runs.tsv`.
M3: the tip was also pushed to `claude/release-native-shared-switch-parts`. Gate run 51532858327 on `14cbe3380` is green. Its parts job ran the product gate only; the lab and native parts were not run. The previous run, 51531523719, was red only on link checks, now fixed.
n1 fixed (the `--cert-sha256` help). m2 (the send's cancel-safety, theory) and n2 (the first socket bound twice) are left: neither is a one-line change.
Not in the gate: `cargo test -p switch-client`. Its older flake (`the_reader_keeps_asking…`, 3–5 of 18 in every arm) has SWITCH-CLIENT-REASK-FLAKE and its review appended.
For the owner: the native client now gives up on a server that accepts and then says nothing, after the same six tries the browser uses, rather than redialling it forever. The lab test the review saw failing was flaky because its own simulated slow link dropped data, and that is fixed. No decision is asked of you.
