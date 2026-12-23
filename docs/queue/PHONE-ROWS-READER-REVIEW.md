state: done
started: 2026-12-23 13:59 UTC
heartbeat: 2026-12-23 14:04 UTC
by: TC7SLN9R
outputs: findings docs/queue/PHONE-ROWS-READER-REVIEW/findings.md (claude/work-ledger); PR 745 not merged; PHONE-ROWS-READER-FIX appended

## Plan

Blind review of PR 745 (`claude/phone-rows-reader` 7140dd940 into `claude/switch-wait-first-ask`), by its brief and the
writer's brief's plan. (1) Read the diff against the brief: option (b), the wait code shared not copied, f/F only from
`broken` rows, README names the reader, nothing outside the brief. (2) Recompute by hand the waits of one round of each arm
from the test fixture and from the fake adb's `phone.py` output; compare with the tool's lines. (3) Rerun the tests and
redo the 7 mutants, add own mutants on the change-1 rule and the switch time. (4) `emulated_rows.py` byte-identical on the
committed emulated runs. (5) Gate as far as this container runs it; CI's run read. Ends "ready to merge: branch, commit"
or B-rows with PHONE-ROWS-READER-FIX and its review appended. Findings in `docs/queue/PHONE-ROWS-READER-REVIEW/findings.md`.

## Resume

2026-12-23 14:03 UTC: 14:25 UTC: hand recomputation done (8 rounds, pace and fill x C0/D1/E-os/E-err, real client rows from runner-cells lost-0-loss0 block 0) and 240/240 equal to committed runs.tsv; 7 writer mutants killed, 5 own, 5 live; B1 found (summary grouped by the setting, §5.3 groups by cellular presence). Next: findings.md, fix rows appended, done.
2026-12-23 13:59 UTC: claimed. Next: the brief.

## Result

Done: blind review of PR 745 (`claude/phone-rows-reader` 7140dd940): one blocker, not merged; PHONE-ROWS-READER-FIX and its review appended. Findings: `docs/queue/PHONE-ROWS-READER-REVIEW/findings.md`.
Checked (measured): waits recomputed by hand from the switch client's own rows (emulated `lost-0-loss0` pace and fill, block 0, C0, D1, E-os, E-err): every value is the tool's. Frame, a_ms, wait_ms and land_ms equal the committed `runs.tsv` in 240 of 240 runs. The writer's 7 mutants all fail the test; 5 of the reviewer's 8 live.
B1: the summary groups rounds by the setting (`pace-1`, `fill-0`, ...). `native-migration.md` §5.3 groups them by whether the cellular network was present ("by that presence, not by the setting"). The reader never reads `cellular_present`.
M1: the test's fill cycles carry `ask` rows, which a client fill never writes. So the branch every phone fill takes (the last frame in flight at the switch) has no test; the code is right on real rows.
m1: tie, block and other-frame mutants live. m2: the PR promises a CI gate that does not run on this branch. m3: medians over landed cycles only.
Gate: stops at its WASM prerequisite here (log `gate.log`). The touched steps were run by hand: both readers' tests, phone_test, the comment budget, the line-doc size.
Fixtures and limits: GitHub runner, emulated link, `dbts_a1` frames, Wi-Fi lost only, the switch put at the netlink time. Behaviour only, no phone's time, no phone rows yet.
For the owner: the tool that will read the phone's network-switch sitting computes each wait correctly. The check was by hand on real client rows. But it sorts the rounds by the phone setting, where the agreed rule sorts them by whether mobile data was actually up. If the two ever disagree, the verdict would be read from the wrong rounds. A small fix row is queued. Nothing for you to decide.
