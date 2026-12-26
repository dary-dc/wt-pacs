state: started
started: 2026-12-26 01:26 UTC
heartbeat: 2026-12-26 01:28 UTC
by: 713pKFdJ
outputs: (none yet)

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
