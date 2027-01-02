state: started
started: 2027-01-02 12:13 UTC
heartbeat: 2027-01-02 18:49 UTC
by: xP8MEh5K
outputs: claude/list-w-arms 6143f5fc90

## Plan

Decided by the brief: arms 2, 4, 6 MiB and the handshake rule (LIST-W-CAUSE §4, reviewed "holds"), today (T) beside them; PR 1108 merged as a second factor at c55, c725, f140 only; cells FLICK, JUMPS, BURST, OPEN-SCROLL, RETURN; the trial's rig, fixtures and corrections.
1. Branch `claude/list-w-arms` from `claude/ordered-list-only-trial`; a lab lever for the handshake rule (`--send-window-from-handshake`, lab-levers only), with a test and its mutant.
2. A second tree: that branch with PR 1108's branch merged (the 1108 arms). Builds: T (release-v0 8f4e57e668), L, L+1108.
3. Rig: arms from env, one server process alive per visit (fewer processes than the trial at f140/f230).
4. Protocol page with decision, outcomes, predictions (LIST-W-CAUSE §5), rounds and cut, pushed before any counted row; the trial's pilot sets n (no new pilot); a host check at f230/f140 uncounted.
5. Rounds interleaved (lab/order.mjs, seeded by round), raw rows pushed as they land; read with against_today.py extended to the new pairs.
6. Results, each disagreement with the predictions explained, verdict with scope, plain-prose paragraph; page copied to docs/queue/LIST-W-ARMS/page.md on the ledger; draft PR into claude/ordered-list-only-trial.
Checked by: the lever's test mutated; the rule of the trial's §2 on every pair; VOID by the one-in-four rule.

## Resume

2027-01-02 18:49 UTC: 18:49 UTC: 514 counted visits pushed, last: 2 c725 RETURN B6: first 1122 steps 204 399 dials 1 . Rounds run in the background (w-arms.sh, FIRST=0 RUNS=10 UNTIL=1798992000); on a restart resume at the first round not whole, dropping its partial rows.
2027-01-02 18:19 UTC: 18:19 UTC: 467 counted visits pushed, last: 2 r150 RETURN L4: first 5440 steps 1438 1608 dials 1 . Rounds run in the background (w-arms.sh, FIRST=0 RUNS=10 UNTIL=1798992000); on a restart resume at the first round not whole, dropping its partial rows.
2027-01-02 17:48 UTC: 17:48 UTC: 431 counted visits pushed, last: 2 r40 BURST L6: first 1687 steps 2 4 485 1562 1577 1553 dials 1 . Rounds run in the background (w-arms.sh, FIRST=0 RUNS=10 UNTIL=1798992000); on a restart resume at the first round not whole, dropping its partial rows.
2027-01-02 17:18 UTC: 17:18 UTC: 388 counted visits pushed, last: 1 f140 JUMPS L2: first 3337 steps 295 339 342 dials 1 . Rounds run in the background (w-arms.sh, FIRST=0 RUNS=10 UNTIL=1798992000); on a restart resume at the first round not whole, dropping its partial rows.
2027-01-02 16:48 UTC: 16:48 UTC: 339 counted visits pushed, last: 1 c55 OPEN-SCROLL BH: first 1619 steps 4 dials 1 . Rounds run in the background (w-arms.sh, FIRST=0 RUNS=10 UNTIL=1798992000); on a restart resume at the first round not whole, dropping its partial rows.
2027-01-02 16:18 UTC: 16:18 UTC: 292 counted visits pushed, last: 1 c725 OPEN-SCROLL B2: first 1006 steps 4 dials 1 . Rounds run in the background (w-arms.sh, FIRST=0 RUNS=10 UNTIL=1798992000); on a restart resume at the first round not whole, dropping its partial rows.
2027-01-02 15:43 UTC: 15:43 UTC: 243 counted visits pushed, last: 1 r150 JUMPS LH: first 4488 steps 1067 1677 1991 dials 1 . Rounds run in the background (w-arms.sh, FIRST=0 RUNS=10 UNTIL=1798992000); on a restart resume at the first round not whole, dropping its partial rows.
2027-01-02 15:07 UTC: 15:07 UTC: 197 counted visits pushed, last: 0 f140 OPEN-SCROLL B2: first 3304 steps 5 dials 1 . Rounds run in the background (w-arms.sh, FIRST=0 RUNS=10 UNTIL=1798992000); on a restart resume at the first round not whole, dropping its partial rows.
2027-01-02 14:31 UTC: 14:31 UTC: 141 counted visits pushed, last: 0 f230 FLICK T: first 453 steps 328 dials 1 . Rounds run in the background (w-arms.sh, FIRST=0 RUNS=10 UNTIL=1798992000); on a restart resume at the first round not whole, dropping its partial rows.
2027-01-02 13:51 UTC: 13:51 UTC: 77 counted visits pushed, last: 0 c725 BURST B6: first 984 steps 2 4 4 399 299 296 dials 1 . Rounds run in the background (w-arms.sh, FIRST=0 RUNS=10 UNTIL=1798992000); on a restart resume at the first round not whole, dropping its partial rows.
2027-01-02 13:21 UTC: 13:21 UTC: 35 counted visits pushed, last: 0 r150 JUMPS L2: first 4269 steps 1457 1677 1671 dials 1 . Rounds run in the background (w-arms.sh, FIRST=0 RUNS=10 UNTIL=1798992000); on a restart resume at the first round not whole, dropping its partial rows.
2027-01-02 12:51 UTC: counted rounds 0-9 started 12:53 UTC after protocol 86af05e527 and host check 4c7752740b; rows land in lab/want-message/rows/w-arms.jsonl (pushed each ~hour). Resume: . $S/env.sh (S=scratchpad; TODAY=/tmp/wt-today 8f4e57e668, WITH1108=/tmp/wt-1108 5dcf175691); FIRST=<next round> RUNS=<left> OUT=lab/want-message/rows/w-arms.jsonl UNTIL=1798992000 lab/want-message/w-arms.sh
2027-01-02 12:28 UTC: protocol pushed 86af05e527 (docs/transport/evidence/w-arms.md) before any counted row; builds T /tmp/wt-today, L here, B /tmp/wt-1108 done; host check round 900 running into lab/want-message/rows/w-arms-host-check.jsonl. Next: counted rounds 0-9: . $S/env.sh; FIRST=0 RUNS=10 OUT=lab/want-message/rows/w-arms.jsonl UNTIL=<2027-01-03 16:00 epoch> lab/want-message/w-arms.sh
2027-01-02 12:23 UTC: lever 60e7b8259e (test mutated), 1108 tree claude/list-w-arms-with-1108 5dcf175691, rig on claude/list-w-arms. Next: builds (T 8f4e57e668 in /tmp/wt-today, L, 1108), clients, fixture, host check, protocol page before counted rows.
2027-01-02 12:13 UTC: claimed. Next: the brief.

## Result
