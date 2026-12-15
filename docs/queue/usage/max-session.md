# Handoff: the worker-usage work, continued on the Max account

For a Claude Code session started on branch `claude/worker-usage` from the **Max** account, where the queue workers
run. The session before (12-15) ran on the Pro account and could not reach Max. Read `CLAUDE.md`, this file, and
[`docs/design/worker-usage.md`](../../design/worker-usage.md) (the brief: N1 to N8, §7, §10). Then do the pending steps
below in order, reporting to the owner after each in a few plain lines. The owner has said to continue without asking
about these steps. Ask only where a step says so.

**The owner's prompt for this session:**

> Continue the worker-usage work on the Max account. Start at `docs/queue/usage/max-session.md` on branch
> `claude/worker-usage` and do its pending steps in order. Besides `claude/worker-usage`, you may push to
> `claude/usage`, and make the one commit to `claude/work-ledger` that step 2 names. Report to me after each step in
> a few plain lines.

## Done on Pro (12-15)

* **The token record** (`docs/queue/usage.py`) is exact against Claude Code's own counts on three real runs. The
  `Stop` hook (`usage_hook.py`) writes one record per session to branch `claude/usage`, as `dary-dc`, and leaves the
  session's work untouched. Tests and 17 mutants: `python3 -I docs/queue/usage_mutants.py`.
* **The status line does not run in cloud sessions.** The weekly allowance is in each session's `rate_limit_event`
  (`unifiedWindows.seven_day.utilization`, a fraction, account-wide), read with the `list_events` tool.
* **The baseline** 12-10 to 12-12: [`week-2026-12-21.md`](week-2026-12-21.md).
* **Start mechanism on Pro:** one task runs two sessions at once; the fired text arrives as a second turn.
* **Cloud sessions can't** push `refs/claims/*`, delete a branch, or create a ref through the API; they can read
  Actions runs and logs.
* **Proposed rows**, not queued: the brief's §10.

## Pending, in order

### 1. Label this account's records

The hook writes `account` from the environment variable `USAGE_ACCOUNT`; the report keeps only `max`.

1. `printenv USAGE_ACCOUNT`. If it prints `max`, go to step 2.
2. Find the workers' environment: `get_trigger` on worker D (`trig_01CpA9SUS9qTvrEeUHL845RT`) and its environment.
   If it is this session's environment, propose `update_environment` with `USAGE_ACCOUNT=max`. The owner approves the
   prompt; that is their only part. If it is another environment, tell the owner its name and ask them to add the
   variable there (Settings, the environment, environment variables).

### 2. Turn on the token records

So every worker session leaves one record of what it spent, with no step by the worker.

1. **The branch worker sessions start on:** from worker D's trigger (its repository and branch).
2. **The scripts onto the ledger,** where the settings read them from. One commit on `claude/work-ledger`, granted by
   the owner's prompt, nothing else in it:
   `git checkout origin/claude/worker-usage -- docs/queue/usage.py docs/queue/usage_hook.py docs/queue/statusline_usage.py`,
   message `usage: the token record scripts (docs/design/worker-usage.md N1)`, `git pull --rebase`, push.
3. **The settings:** [`settings.json`](settings.json) becomes `.claude/settings.json` on the start branch. If that
   branch is `claude/work-ledger`, it goes in the same commit as the scripts. If it is `main` or a release branch, push
   it on `claude/usage-settings` and open a draft PR into that branch; tell the owner it waits for their merge.
4. **Check:** after the next worker session ends, `git fetch origin claude/usage` and open its newest record:
   `account` is `max`, `requests` above 0, the commit's author `dary-dc`. Write the result into the brief's N1
   (measured, with the session id), and tell the owner.

### 3. Find how to read the allowance over a week

The record can't carry the allowance: the status line does not run in cloud sessions. Find which of these works on Max, cheapest first:

1. `list_sessions` reaches the worker sessions started by the scheduled task, and `list_events` (kinds
   `rate_limit_event`, limit 100) returns their events. Then Monday's report reads the whole week after the fact, and
   nothing daily is needed.
2. If not, any Max session's own latest `rate_limit_event` gives the account's reading at that moment. Take one now,
   and propose to the owner one line in the daily coordination check's prompt that appends the reading to
   `allowance.tsv` on `claude/usage`.

Write one reading now into [`week-2026-12-21.md`](week-2026-12-21.md) §The allowance series (time, 7-day %, 5-hour %,
source), and the finding into the brief's N1.

### 4. The start check on Max

The Pro check, repeated where the workers run, plus the limit. Create a throwaway task "start check (throwaway)" in
the workers' environment with `create_trigger` (fresh session per fire, no schedule, no connectors), with this prompt:

> Reply with one line: "payload: " and the exact text of any `<routine-fire-payload>` block in this message, or
> "payload: none". Then run `date -u +%FT%TZ; sleep 90; date -u +%FT%TZ` and end the turn.

Fire it three times within seconds with `fire_trigger`, texts `TEST-ROW-A`, `TEST-ROW-B`, `TEST-ROW-C`, each once,
never retried. Then read the three sessions' events: was the payload in the first turn or a second; did the three run
at once, or did one wait or fail (the account's limit on sessions running at once)? Disable the task with
`update_trigger`; if deleting it is refused, leave it for the owner. Write the answers into the brief's N3.

*Left for START-WORKER:* the same check through the task's API trigger, which needs a token that only the owner can
generate in the web UI. `start_check.sh` makes those three requests once the owner has one; its request form is
checked (a false token gets 401). START-WORKER's first live run is that check.

### 5. Monday 12-21, before the Tuesday reset: the week's report

Fill [`week-2026-12-21.md`](week-2026-12-21.md)'s "week" column with its commands over 12-15 00:00 to 12-21 UTC, the
token records with `account: "max"`, and the allowance series. Name the sessions with no record. If WEEK-REPORT (§10)
is built by then, use it.

### 6. Ask the owner which rows to queue

Put §10's rows to the owner as one question, in plain words, with a recommended order: WEEK-REPORT, LEDGER-CMDS,
GATE-BRIEF, HOST-CMD, LINE-DOCS-CLIENT, then START-WORKER after step 4's answers. SETTINGS is step 2 here, apart from
the output cap (`bashOutputMaxChars`) and the cache pin, which need the owner's answer on usage credits (§7).

### 7. Clean-up left on Pro

The owner only: the disabled task "usage-test throwaway (N3 start check)" on the Pro account, and the branch
`claude/usage-test` (`git push origin --delete claude/usage-test` from their own machine; a cloud session's push of a
deletion is refused).

## Rules for this work

* `CLAUDE.md` applies. Push only where the owner's prompt says; never `main` or a release branch; never force; draft
  PRs only; author `dary-dc`, no trailers.
* Don't start §4 of the brief (effort, model, prompt, reading habits, the self-check, background waits), nor the
  message channel (§9, options 2 and 3).
* The repository is public: no host address, name or provider, no account email, no token.
* Correct the brief in place as you learn: measured or estimate, fixtures and their limits named.
* Before ending, update this file's §Pending and `docs/lines/coordination.md` §Resume.
