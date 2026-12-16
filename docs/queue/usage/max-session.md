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

## Done on Max (12-15 to 12-16)

* **Step 1:** this session's environment has `USAGE_ACCOUNT=max`, but the workers run in the environment "Default"
  (worker D's and E's 12-12 sessions), which a session cannot edit. The owner was asked to add it there.
* **Step 2:** the scripts and `.claude/settings.json` on `claude/work-ledger` (`ed617021f`), where a push-started
  worker begins; a scheduled worker begins on `main`: the settings on `claude/usage-settings`, draft PR #528 into
  `main`, for the owner's merge.
* **Step 3:** option 1 works, through the records' `remote_session` ids (brief N1). First reading in the week file.
* **Step 4:** three at once on Max; payload in a second turn (brief N3). The task "start check (throwaway)"
  (`trig_017DdCYoBDaRPh8GJsPPPb5E`) is disabled, kept so its sessions stay readable.
* **Step 6:** the owner's answers are in the brief (§7, §10): all rows in the recommended order; no usage credits.

## Pending, in order

1. **The owner:** `USAGE_ACCOUNT=max` in the environment "Default"; merge PR #528; enable the workers when wanted.
2. **The check of step 2:** after the next worker session ends, `git fetch origin claude/usage` and open its newest
   record: `account` is `max`, `requests` above 0, the commit's author `dary-dc`. Write the result into the brief's N1
   (measured, with the session id). The workers were all disabled on 12-16, so no record yet.
3. **Queue §10's rows** in the owner's order, in the open queue file on `claude/work-ledger`. A session needs the
   owner's grant to write the ledger for it; this one had one commit there, spent on step 2.
4. **Monday 12-21, before the Tuesday reset: the week's report.** Fill [`week-2026-12-21.md`](week-2026-12-21.md)'s
   "week" column with its commands over 12-15 00:00 to 12-21 UTC, the token records with `account: "max"`, and the
   allowance series (one `list_events`, kind `rate_limit_event`, per record's `remote_session`). Name the sessions with
   no record. If WEEK-REPORT is built by then, use it.
5. **START-WORKER's token check:** `start_check.sh` once the owner has generated the task's API token.
6. **Clean-up, the owner only:** the disabled Pro task "usage-test throwaway (N3 start check)", the branch
   `claude/usage-test`, and when no longer needed the Max task "start check (throwaway)".

## Rules for this work

* `CLAUDE.md` applies. Push only where the owner's prompt says; never `main` or a release branch; never force; draft
  PRs only; author `dary-dc`, no trailers.
* Don't start §4 of the brief (effort, model, prompt, reading habits, the self-check, background waits), nor the
  message channel (§9, options 2 and 3).
* The repository is public: no host address, name or provider, no account email, no token.
* Correct the brief in place as you learn: measured or estimate, fixtures and their limits named.
* Before ending, update this file's §Pending and `docs/lines/coordination.md` §Resume.
