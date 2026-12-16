# CMDS-FIX

The four findings of LEDGER-CMDS-REVIEW and HOST-CMD-REVIEW that `docs/queue-usage-2026-12-16.md` §CMDS-FIX decides,
on `claude/host-cmd` from `1b91d9d73` (it carries `claude/ledger-cmds`, left where it is). Nothing else changed.

| finding | change | test | on `1b91d9d73` | after |
| --- | --- | --- | --- | --- |
| F1: `take` claimed a `blocked` row | `claim` accepts `none` and `stalled` only | `test_refuses_running_and_done` adds a blocked row `BLK` | fails (`claimed BLK`) | passes |
| F2: no test of two finishes at once | none (the code was right) | `test_racing_finishes_keep_both_lines`, the review's `race_test.py` moved in | passes; fails on the review's `stale-log-on-rebuild` mutant | passes |
| M1: a hold with an empty heartbeat line was taken at once | `held` counts from `since`; refuses when neither line reads | `test_empty_heartbeat_counts_from_since`: 59 min refused, 61 taken, neither readable refused | fails (59 min taken) | passes |
| M2: two checks untested | none (the code was right) | `test_repeated_job_id_refused`, `test_wait_needs_an_asked_job` | pass; fail on the review's `job-unique` and `wait-needs-job` mutants | pass |

The real 12-11 case (`9cc1f3c81`, H2-ARM-EXT's hold written by hand with `heartbeat: ` empty) is now refused at 22:20:
`python3 -I ../HOST-CMD-REVIEW/empty_heartbeat.py . ../HOST-CMD-REVIEW/lock-9cc1f3c81.md` on the ledger prints
`refused: held by H2-ARM-EXT (session XynRZNcy) since 2026-12-11 22:10 UTC, heartbeat` (*measured*).

**F1's replay.** The three "blocked, re-taken" claims are the coordinator's re-queues, not worker claims (the review's
F1); `replay.py` now expects `take` to refuse them, and it does, 3 of 3. `replay.txt` re-run at its default
(`da543e44f`, since 12-06): identical but for the blocked tally (`refused pass 3` in place of the seven takeable checks).
A coordinator re-queue is still written by hand, as before.

**Mutants** (`mutants.sh`, `mutants.txt`; *measured*): each fix undone and each review survivor re-run. Killed: F1
undone, `stale-log-on-rebuild`, M1 undone (heartbeat only), M1 taking an unreadable hold, M1 crashing on one,
`job-unique`, `wait-needs-job`. Survive as the reviews expected, out of this row's scope: `stale-due-on-move` (F3,
near-equivalent), `answered-needs-status` (n1, near-equivalent), `crashed-summary` and `scrubbed-summary` (m1, not decided
here). Earlier mutants re-run: `HOST-CMD/mutants.sh` 14 of 14 killed (its stale-threshold pattern follows the changed
line), `LEDGER-CMDS/mutants.sh` 8 of 8 (its takeable-check pattern likewise).

**Tests**: `ledger_test.py` 12 and `host_test.py` 13 pass (about 8 s and 20 s).

**Fixtures and limits**: the tests' throwaway local origin (a bare repository and clones; fake `lab-host/jobs` and
`lab-host/results` branches), not GitHub, not the real runner; no host job sent. The replay reads `claude/work-ledger`'s
history from 12-04 (shallow before). `gate.sh` not run: nothing under `server/` or the client changed.
