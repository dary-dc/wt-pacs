state: done
started: 2026-12-24 07:32 UTC
heartbeat: 2026-12-24 08:02 UTC
by: 1HZFttGS
outputs: docs/queue/NATIVE-SHARED-SWITCH-PARTS-FIX-REVIEW/findings.md (ledger de2e67038); reviewed claude/native-shared-switch-parts 14cbe3380, PR 788, not merged

## Resume

2026-12-24 07:50 UTC: 2026-12-24 07:50 UTC: lab suite 3 arms x 12 rounds interleaved running (scratchpad m/suite.py, 7 rounds in); next: slow-link test alone with RcvbufErrors, findings, done
2026-12-24 07:39 UTC: 2026-12-24 07:39 UTC: native tests 30 pass at 14cbe3380; mutants of redial.rs 12/15 killed (survivors: give-up keeps fill, dial ignores self.deadline, dialled_at never set); CI read (51532858327 product green at tip, 51531413009 native+lab green at eac1dd580, code-identical); next: lab suite tip/1847dba7b/2f8e2b6ad interleaved
2026-12-24 07:33 UTC: 2026-12-24 07:33 UTC: reading the fix (1847dba7b..14cbe3380) in /tmp/wt-tip and /tmp/wt-base; next: client/native tests, mutants, lab suite tip vs base interleaved, CI run 51532858327
2026-12-24 07:32 UTC: claimed. Next: the brief.

## Result

Blind review of the fix on `claude/native-shared-switch-parts` (`1847dba7b..14cbe3380`, PR 788): no blocker. **Ready to merge: `claude/native-shared-switch-parts`, `14cbe3380`.** Findings: `docs/queue/NATIVE-SHARED-SWITCH-PARTS-FIX-REVIEW/findings.md`.
B1, M1, M2, M3 and the earlier m1 closed: one try count in `dial` (a silent session spends one; the review's test passes, stricter), retries start to start, the deadline doubling only on its own expiry, a failed bind retried; client/native 30 tests pass; CI gate green on the tip (run 51532858327) and its native and lab parts on the code-identical `eac1dd580` (run 51531413009). Nothing else changed.
B2: the lab suite, 3 arms x 12 interleaved: the slow-link test failed 3 before the change, 4 at it, 1 at the fix, so the change did not cause it. The fix's cause holds: kernel drops 450–504 a run before, 85–96 after.
M1 (not blocking): the relay still drops datagrams and the test still failed once; §7's "losing none" and "0 of 18" do not hold. SWITCH-CLIENT-SLOW-LINK-DROPS and its review appended.
m1: 3 of 15 mutants survive (the doubled deadline never seen on a dial; the 1 s spacing checked only against its own field; the give-up keeping the fill). m2, m3, n1: wording in `first-version.md` §3 rule 5 and page §6.
For the owner: the native client's retries now match the browser's, and nothing in the code blocks a merge. One lab test, which is not part of the gate, still fails now and then because its simulated slow link loses some data. A follow-up row fixes that. No decision is asked of you.
