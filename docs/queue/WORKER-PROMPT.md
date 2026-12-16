state: done
started: 2026-12-16 03:30 UTC
heartbeat: 2026-12-16 03:33 UTC
by: hrQ2jptW
outputs: claude/worker-prompt 3418e7b2d, draft PR 541
## Resume
2026-12-16 03:31 UTC: procedure and prompt edited on claude/worker-prompt 3418e7b2d. Next: the check on a throwaway origin (a past row's take, beat, done by the new text), then the draft PR into claude/work-ledger.
2026-12-16 03:30 UTC: claimed. Next: branch claude/worker-prompt from claude/work-ledger; read ledger.py and host.py usage and tests; edit the worker's procedure (docs/queue-2026-11-24.md) and docs/queue/usage/worker-prompt.txt where a command replaces a step; check on a throwaway origin.

## Result

Changed on claude/worker-prompt 3418e7b2d (draft PR 541 into claude/work-ledger): `docs/queue-2026-11-24.md` steps 1, 5, 7 and No work lost; four clauses of `docs/queue/usage/worker-prompt.txt` (claim, heartbeat, host wait, finish). Nothing else.
Step 1 copies ledger.py and host.py to /tmp/wt-queue (they are not on main, where a worker starts); step 5 `ledger.py take <ROW>` (lost: back to step 4 once); step 7 line doc, then `ledger.py done`; heartbeat `ledger.py beat`; code rows `gate.sh --brief --log`; host rows `host.py hold|free|run|wait`.
The host wait in the prompt is `HOST_WAIT_SECONDS=1800 host.py wait` in the background: host.py's default 9 minutes would mean a turn every 9 minutes against the prompt's 30 (derived from host.py; the reviewer should weigh it).
Check (measured): throwaway bare origin seeded with the ledger at 38911ff6c~1 plus the commands; CMDS-FIX taken, beaten, done by the new text word for word:
three commits as dary-dc, header fields as the real claim's, Resume and Result filled, one DONE.log line; a second take printed "lost: CMDS-FIX is done" and exited 1; host.py hold and free one commit each.
This row's own heartbeat was written with ledger.py beat on the real ledger, and this finish with ledger.py done.
Limits: run/wait not exercised here (HOST-CMD's 13 tests cover them); gate.sh --brief is not on this branch (claude/gate-brief), not run; check_links unresolved count unchanged (1561).
For the owner: workers used to write their claim, heartbeats and finish by hand (edit, commit, rebase, push, each a turn). The procedure now tells them to run one command for each, which writes the same files from the clock and the session id. A review reads it next; the coordinator then puts the new prompt on the worker task.
