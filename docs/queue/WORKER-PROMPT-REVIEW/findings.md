# WORKER-PROMPT-REVIEW: findings on PR 541 (`claude/worker-prompt` 3418e7b2d)

Read blind against `docs/queue/ledger.py`, `docs/queue/host.py` and their tests on `claude/work-ledger` (3098c2859).
The diff touches two files only: `docs/queue-2026-11-24.md` (steps 1, 5, 7 and §No work lost) and four clauses of
`docs/queue/usage/worker-prompt.txt` (claim, heartbeat, host wait, finish). Nothing else changed.

## Blocker

**B1. `HOST_WAIT_SECONDS=1800` in the prompt lets a waiting row's hold on the lab host go stale.**
`host.py` (verbatim): `STALE_SECONDS = 3600`, `BEAT_SECONDS = 1800`; `keep_held` beats the hold only
"when its heartbeat is half an hour old", and only when `wait` or `run` starts; `wait_for` never beats while it waits.
Derived: a wait that starts at a heartbeat age of 29 min and runs its 30 min ends at age 59 min; one more minute
(the worker's turn, its `ledger.py beat`) and the hold is past `STALE_SECONDS`, so another row's `host.py hold`
takes it, and the waiting row's next `wait` is refused ("does not hold the host"). The lab host's one-at-a-time rule
(`docs/queue-2026-12-09.md` §The host is one at a time) is then broken by the procedure itself. With `host.py`'s
default 540 s the worst age is 29 + 9 = 38 min, so the PR introduces the gap.
Measured (intervention, `hold_gap.py` here, on `host_test.py`'s throwaway origin): a lock held by ROW-A with its
heartbeat 29 min old, `host.py wait` that times out (exit 3) leaves the lock unchanged; a lock 60 min old is taken by
ROW-B's `host.py hold` ("taken: from ROW-A's stale hold").
Fix (for WORKER-PROMPT-FIX to choose): a prompt wait no longer than `STALE_SECONDS - BEAT_SECONDS` less a margin for
the turn (for example 1500 s, worst age 54 min), or `wait_for` beats the hold while it waits; a test that fails on
3418e7b2d either way.

## Minor

**m1.** §No work lost's gate bullet writes the log to `<ledger checkout>/docs/queue/<ROW>/gate.log` and "pushes that
log to `claude/work-ledger`", but the other ledger steps now need no ledger checkout (`ledger.py` commits without a
work tree), and no command pushes the log: the worker must keep a checkout and push by hand. Either say how, or give
`ledger.py beat` a way to carry a file.

## Checked, no finding

* Step 1's copy runs as written; `python3 -I /tmp/wt-queue/host.py` imports `ledger` from its own folder (its
  `sys.path.insert`), so both files must be copied, as the text says.
* Step 5: `take ROW` claims a row with no status file or a stalled one, prints the table line and brief, and for a
  stalled row its Resume and output branch's tip; any other state or a concurrent change prints `lost:` and exits 1.
* Step 7: `done` refuses a result over 15 lines and a row claimed by another session, writes state, heartbeat,
  outputs, Result and the DONE.log line in one commit; a repeat is a no-op.
* `beat`: heartbeat from the clock, the line on top of the Resume, `--outputs` rewrites `outputs:`.
* `host.py run|wait` exit codes 0/3/1 and the copy to `docs/queue/<ROW>/<JOB>/` are as the procedure says.
* `by:` comes from `CLAUDE_CODE_REMOTE_SESSION_ID`, present in this cloud session; this row's heartbeat was written
  with the step-1 copy and `ledger.py beat`, and its finish with `ledger.py done`, following the new text.
* `ledger_test.py` and `host_test.py`: ok on 3098c2859.

Fixtures and limits: one throwaway bare origin (host_test's `Origin`); no real lab-host job run; `gate.sh --brief`
read on `claude/gate-brief`, not run.
