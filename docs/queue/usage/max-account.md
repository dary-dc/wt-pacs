# What the owner does on the Max account

The steps of [`docs/design/worker-usage.md`](../../design/worker-usage.md) that only the Max account can take, where the
queue workers run. The session that wrote this ran on the Pro account and could not reach Max. Steps 1 to 3 turn on
this week's measurements; step 4 is a check needed before START-WORKER; step 5 is clean-up on Pro.

## 1. Label the Max account's sessions

At claude.ai/code, open the cloud environment the queue workers use, and add the environment variable
`USAGE_ACCOUNT=max`. If a local Claude Code on the Max account works on this repository, add
`{"env": {"USAGE_ACCOUNT": "max"}}` to that machine's user settings too.

*Why:* each usage record says which account it came from, and the week's report keeps only `max`. Checked on Pro
(12-15): the variable, set in a cloud environment, reaches the hook.

## 2. Turn on the usage records

1. Put the three scripts on the ledger, where the settings read them from:

   ```bash
   git fetch origin claude/work-ledger claude/worker-usage && git checkout claude/work-ledger && git pull --rebase
   ```

   ```bash
   git checkout origin/claude/worker-usage -- docs/queue/usage.py docs/queue/usage_hook.py docs/queue/statusline_usage.py
   ```

   ```bash
   git commit -m "usage: the token record scripts (docs/design/worker-usage.md N1)" && git push origin claude/work-ledger
   ```

2. Find the branch the worker task starts on: open the task "wt-pacs queue worker (Opus) D" at claude.ai/code/routines,
   and read its repository's branch.
3. On that branch, copy [`settings.json`](settings.json) to `.claude/settings.json`, commit and push. Every session
   started on that branch then writes one record per turn to the branch `claude/usage` (the first record creates it).
   A Pro session started there records `account: "pro"`, which the report leaves out.
4. After the next worker session ends, check that a record arrived:

   ```bash
   git fetch origin claude/usage && git ls-tree -r --name-only origin/claude/usage | tail -3
   ```

   Open one record: `account` must read `max`, and `requests` must be more than 0.

*What is checked:* on Pro, the same settings wrote a correct record from a cloud session (12-15). *Not checked:* a
session started by a scheduled task, and the Max environment. The status line in `settings.json` serves local sessions
only; it does not run in cloud sessions.

## 3. Read the weekly allowance once a day

The workers' share of the weekly allowance is this week's bottom line. A cloud session can't record it by itself. Once
a day, around the same hour, do one of:

* open claude.ai/settings/usage on the Max account and write down the weekly and 5-hour percentages with the time; or
* in any session on the Max account, ask: *"Run `list_sessions` with mine=true, take the most recent session that has
  ended, run `list_events` on it with kinds `rate_limit_event` and limit 100, and give me the last event's time and its
  `unifiedWindows.seven_day.utilization` and `five_hour.utilization`."* (These are fractions: 0.11 is 11 %.)

Give the readings to the session that writes Monday's report (`docs/queue/usage/week-2026-12-21.md`). The WEEK-REPORT
row would make this a script step.

## 4. The start check (before START-WORKER is built)

It answers three questions on Max that the Pro test could not: does the real API trigger deliver its text in the first
turn or a second, as `fire_trigger` did on Pro; do three sessions run at once; what happens at the account's limit.

1. At claude.ai/code/routines, create a task named "start check (throwaway)" in the workers' environment, with no
   schedule, no connectors, and this prompt:

   > Reply with one line: "payload: " and the exact text of any `<routine-fire-payload>` block in this message, or
   > "payload: none". Then run `date -u +%FT%TZ; sleep 90; date -u +%FT%TZ` and end the turn.

2. Add an API trigger to it and generate the token. It is shown once: keep it in your terminal only.
3. From a terminal in a checkout of this branch:

   ```bash
   read -rs ROUTINE_TOKEN && export ROUTINE_TOKEN
   ```

   ```bash
   docs/queue/usage/start_check.sh trig_<the task's id>
   ```

   It fires the task three times, once each, and prints each answer with its HTTP status. It never retries: a request
   that fails may still have started a session. Checked 12-15 with a false token: the endpoint answers 401 "Invalid
   bearer token", so the request's form is accepted.
4. Open the three sessions it names and note:
   * whether the first answer reads `payload: TEST-ROW-…` (the text came with the prompt) or `payload: none`, followed
     by a second turn that has it (as on Pro);
   * whether the three date lines overlap (three at once), or a session waited or failed (the account's limit).
5. Delete the token (the trash icon next to **Regenerate**) and the task. Give the answers to the next session, or
   write them into `docs/design/worker-usage.md` N3.

## 5. Clean-up on the Pro account

Two things the Pro session was not allowed to remove:

* the disabled task "usage-test throwaway (N3 start check)" at claude.ai/code/routines;
* the scratch branch `claude/usage-test` (test records only): `git push origin --delete claude/usage-test`.

## Later: when START-WORKER is queued

Its token and the GitHub environment `worker-start` are plans-and-starts' owner steps
([`docs/design/plans-and-starts.md`](../../design/plans-and-starts.md) §2, *What the owner does, once*), with one change
from the Pro check: the fired task gets its own prompt, which waits for the row in a second turn.
