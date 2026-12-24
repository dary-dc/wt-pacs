state: done
started: 2026-12-24 15:24 UTC
heartbeat: 2026-12-24 16:08 UTC
by: qmJiT1eS
outputs: docs/queue/SWITCH-CLIENT-SLOW-LINK-LOADED-REVIEW/findings.md (e3619d3d3); reviewed claude/native-shared-switch-parts e7f5e5df7, PR 788; ready to merge, not merged

## Plan

Decided: whether `claude/native-shared-switch-parts` at e7f5e5df7 (fix 496d2799b) is ready to merge. Checked, simplest first:
1. Nothing outside the brief changed: the diff of 496d2799b and e7f5e5df7 against their parent, read file by file.
2. The cause shown: the relay-drop rows (mech-runs.tsv, cause-runs-*.tsv) recomputed; the protocol commits (dcea2d291, e3b62b310) older than the first counted row.
3. The counts rerun interleaved: before and after built here, `SWITCH-CLIENT-RECONNECT-SILENCE/runs.py` (1 3), plus the mechanism count by `mech.py` if it runs within the row's time.
4. The mutant redone (the read hook's silence restart removed fails the test); the 4 MiB buffer reverted shows drops again.
5. The simpler form looked for (a larger silence; the buffer size; where it is set).
Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-24 15:48 UTC: counted rerun done 15:48: slow-link test before 0/54, after 0/54 (inconclusive by the protocol); one other failure after (a_dark_path_changes_once_per_silence, handshake timed out, seen before the fix in RECONNECT-SILENCE gaps-runs). mech.py running from 15:48 (~28 min, scratchpad mech-runs.tsv); then rows in, verdict
2026-12-24 15:39 UTC: counted rows so far pushed (count-runs.tsv); chain.sh still running (runs.py then mech.py, scratchpad); CI 51610140241 green on e7f5e5df7 read; merged onto claude/native-nearby-depth in scratch: line docs within 12 288
2026-12-24 15:28 UTC: diff read (run.rs relay() + docs only; relay() also serves the dark relays); counts recomputed (mech: 3 other-test failures unnamed vs §7.5's 'no other test failed'); mutant 3/3 redone. Running chain.sh from 15:28: runs.py 1 3 (scratchpad count-runs.tsv, ~25 min) then mech.py 20 rounds (mech-runs.tsv, ~28 min); copy rows to docs/queue/SWITCH-CLIENT-SLOW-LINK-LOADED-REVIEW/ as they land
2026-12-24 15:24 UTC: claimed. Next: the brief.

## Result

No blocker. Ready to merge: claude/native-shared-switch-parts, e7f5e5df7 (fix 496d2799b, PR 788 draft into claude/native-nearby-depth).
Diff read: the test relay's socket buffer (lab, mod tests) and shared-switch-parts.md §7.2/§7.3/§7.5, one line of docs/lines/native.md; nothing else. Line docs within size merged onto the target; CI gate 51610140241 on e7f5e5df7 green (read).
Protocol commits precede their runs; every number in §7.5 recomputed from the row's rows (derived) and matches.
Rerun here, interleaved, same seeds (one cloud container, 4 CPUs, debug, loopback, rmem_max 4 MiB; measured): counted run (runs.py 1 3, 18 rounds) slow-link failures 0/54 before, 0/54 after, inconclusive by the protocol; mechanism run (mech.py, 20 rounds) relay drops in 10/60 suites before (3-99), 0/60 after; slow-link failures 3/60 before (2 with 16 and 12 drops), 0/60 after. Cause and fix reproduced.
Mutant redone: the read hook's silence restart removed fails the test 3 of 3.
Minors for the gathering row (docs/queue/SWITCH-CLIENT-SLOW-LINK-LOADED-REVIEW/findings.md): m1 §7.5's "no other test failed" is untrue of the row's mechanism rows (3 unnamed failures); m2 the buffer covers the dark relays too, not only the slow one; m3 inert at the common 212 992 rmem_max (a CI runner), unmeasured there.
For the owner: the fix to a lab test that sometimes saw a network change that was not there holds up: on a second busy machine run, the test's stand-in for a slow network lost packets in 10 of 60 runs before the fix and none after, and the false change went with it. Three wording slips in the write-up are listed for later. No decision is asked of you beyond the merge.
