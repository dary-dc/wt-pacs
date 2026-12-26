state: done
started: 2026-12-26 01:26 UTC
heartbeat: 2026-12-26 01:32 UTC
by: 713pKFdJ
outputs: docs/queue/SWITCH-CLIENT-KEEP-ON-LOST-REVIEW/findings.md (d89608ac4); PR 949 not merged

## Plan

Decided: a blind review of PR 949 (claude/switch-client-keep-on-lost at 1c955b835, into claude/release-v0); nothing merged (row: "not merged").
1. Read the diff against its base and the switch-client code it changes; nothing outside the brief changed.
2. Rerun cargo test -p switch-client at the head (three times); the new test at the parent (fails or does not compile).
3. Redo mutants: routed check dropped from the netlink path, lose_old's retire dropped, fill re-ask back to one by one; each must fail a test.
4. An arrival still makes before it breaks: the existing arrival test passes, and a mutant that retires the old on arrival fails it.
5. Look for the simpler form; note RECONNECT-KEEPS-DEAD-WIFI's (PR 945) choice is its review's, not this one's.
Checked by: cargo test -p switch-client, mutants, scripts/gate.sh --parts lab where it runs.

## Resume

2026-12-26 01:28 UTC: Suite 26/26 x3 at 1c955b835 (worktree /tmp/rv, CARGO_TARGET_DIR=/tmp/rv-target, cd lab/switch-client; cargo test). Next: new test at parent, mutants M1 routed-on-netlink dropped, M2 lose_old no retire, M3 fill re-ask one by one, M4 arrival retires old.
2026-12-26 01:26 UTC: claimed. Next: the brief.

## Result

Done, not merged. PR 949 at 1c955b835 has a blocker. Which of PR 949 and PR 945 is kept is RECONNECT-KEEPS-DEAD-WIFI-REVIEW's choice, and it had not been made at 01:26.
Rerun (measured on loopback in this container, debug build, 8 frames of 8 MiB): 26 of 26 tests pass, three runs. The new test cannot compile at the parent. The parent's behaviour, written as a mutant, fails it.
Mutants: no retire at the loss, and a fill re-asked one by one, each fail the new test. An arrival that breaks fails the arrival test, so an arrival still makes before it breaks. The routed check without the network mark fails the path test.
M1 (major): the rtnetlink line that reads the loss survives its mutant, 26 of 26 still passing. A four-line test seam was tried here and closes it.
B1 (blocker): CI's gate is red on PR 949 (run 51877154280). check_links reports one unresolved path that this PR adds, in the switch-client README line 41: native-transport-arms.md, which exists only on PR 925's branch. The parent's CI gate was green.
gate (lab) also failed, on a server test with "Address already in use". server/ is untouched, so this reads as a flake. It was not rerun.
Minors m1 to m3 are theory or wording. Line docs are within size on the merged tree.
Fix rows appended: SWITCH-CLIENT-KEEP-ON-LOST-FIX and its review. They run only if the choosing review keeps this branch.
Findings: docs/queue/SWITCH-CLIENT-KEEP-ON-LOST-REVIEW/findings.md.
No line doc changed: a review has no output branch.
