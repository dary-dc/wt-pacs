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

## Done on Max (12-15 to 12-16, before the queue run)

* **Step 1:** this session's environment has `USAGE_ACCOUNT=max`, but the workers run in the environment "Default"
  (worker D's and E's 12-12 sessions), which a session cannot edit. The owner was asked to add it there.
* **Step 2:** the scripts and `.claude/settings.json` on `claude/work-ledger` (`ed617021f`), where a push-started
  worker begins; a scheduled worker begins on `main`: the settings on `claude/usage-settings`, draft PR #528 into
  `main`, for the owner's merge.
* **Step 3:** option 1 works, through the records' `remote_session` ids (brief N1). First reading in the week file.
* **Step 4:** three at once on Max; payload in a second turn (brief N3). The task "start check (throwaway)"
  (`trig_017DdCYoBDaRPh8GJsPPPb5E`) is disabled, kept so its sessions stay readable.
* **Step 6:** the owner's answers are in the brief (§7, §10): all rows in the recommended order; no usage credits.

## Done on Max, 12-16 00:30 to 01:55 UTC: the usage queue run

`docs/queue-usage-2026-12-16.md` on `claude/work-ledger` (the owner's word, all of §10). Each row ran in its own session,
started from this session with `create_session` (the repository attached, the row in `append_system_prompt`:
[`row-session-prompt.txt`](row-session-prompt.txt)); each needed the owner's approval of that one call. Every status
file is `done`, every `DONE.log` line written, every branch pushed (checked 01:56):

| row | outcome |
| --- | --- |
| WEEK-REPORT | `claude/week-report` `73cf7f555`, draft PR 529 into `claude/worker-usage` |
| WEEK-REPORT-REVIEW | blocker B1 (`DONE.log` stamps `…T01:45Z` skipped silently), fixed by the review at `32703a4ab` on `claude/week-report-review`; 3 mutants letting `pro` records in survive (not a blocker) |
| LINE-DOCS-CLIENT | `claude/line-docs-client` `532016359`, draft PR 530 into `claude/release-v0`; `client.md` 111 963 → 14 124 bytes; map on the ledger |
| LINE-DOCS-CLIENT-REVIEW | blocker: open draft PRs 389, 394, 395, 397, 400 dropped and mapped "done"; fixed by the review at `abab67a3d` on `claude/line-docs-client-review`, map corrected in place |
| LEDGER-CMDS | `claude/ledger-cmds` `002c7477a`, draft PR 531 into `claude/work-ledger` |
| LEDGER-CMDS-REVIEW | no blocker; F1 `take` accepts a blocked row, F2 no test for a lost `DONE.log` line when two rows finish at once: both before the procedure names the commands; the 4 refused duplicates are races of 12-06/07, before the baseline |
| GATE-BRIEF | `claude/gate-brief` `7ae9a7141`, draft PR 533 into `claude/release-v0`; passing run 1 701 bytes against 14 667 |
| GATE-BRIEF-REVIEW | no blocker; two nits |
| START-WORKER | `claude/start-worker` `c26ba6d9a`, draft PR 532 into `main`; live checks wait on the owner (`docs/worker-start.md` §Owner on that branch) |
| START-WORKER-REVIEW | no blocker; F1 (a fired row listed up to 30 min before its not-before) before go-live |
| SETTINGS-CAP | `claude/settings-cap` `a4ef68187`, draft PR 534 into `main`; found the hook fails in a single-branch clone of `main` (no `origin/claude/work-ledger`) |

Fixed here after SETTINGS-CAP: PR 528's hook fetches the ledger branch when the clone lacks it (`claude/usage-settings`
`d1bb3c43d`; tested in a `main`-only clone, the old command failing with the same error). `claude/settings-cap` was cut
before it: rebase or merge it on `claude/usage-settings` before PR 534.

## Pending, in order: for a local session (the owner's choice, 12-16 01:58)

A local session acts as the owner, so its approvals can be granted once (`/permissions`) and it can run worker D
(`RemoteTrigger`), which no cloud session may (N3). It starts with a small context; this session's coordinating cost
$13.33 at list price, mostly re-reading its own 410 000-token context on each wake (N3).

1. **Two fix checks, as rows.** Append below WEEK-REPORT-REVIEW and LINE-DOCS-CLIENT-REVIEW in the queue file (one
   ledger commit):
   * `| WEEK-REPORT-FIX-REVIEW | 12-16 02:00 | WEEK-REPORT-REVIEW done | a session that wrote none of WEEK-REPORT, its review or the fix: B1 closed (both stamp forms read, an unreadable line stops the script; the fix's test fails on 73cf7f555 and passes on 32703a4ab), nothing else changed; with no blocker, claude/week-report fast-forwarded to 32703a4ab (never the findings commit 2b31a866f, never forced); findings in its status file | 12-17 12:00 |`
   * `| LINE-DOCS-CLIENT-FIX-REVIEW | 12-16 02:00 | LINE-DOCS-CLIENT-REVIEW done | a session that wrote none of LINE-DOCS-CLIENT, its review or the fix: PRs 389, 394, 395, 397, 400 back in client.md as open, map l.615 and l.824 corrected, the two minors, nothing else changed; with no blocker, claude/line-docs-client fast-forwarded to abab67a3d (never forced); findings in its status file | 12-17 12:00 |`
2. **Start the due rows:** HOST-CMD, SETTINGS-CAP-REVIEW and the two fix checks; then HOST-CMD-REVIEW. Either
   enable worker D and `RemoteTrigger` run it once per due row, 2 to 3 minutes apart (each takes the next unclaimed due
   row; every finished row's push then starts the next), or `create_session` per row with
   [`row-session-prompt.txt`](row-session-prompt.txt) (`ROWNAME` replaced; for a review, name the work under review).
   Check each claim on the ledger within 2 minutes; a session that reports a refused push or an approval wait is ended.
3. **The ledger's `.claude/settings.json`** gets the same fetch line as `claude/usage-settings` `d1bb3c43d` (sessions
   started on the ledger have the ref today, so this keeps the two copies equal).
4. **The owner's merges and steps:** PR 528, then PR 534 (rebased); PRs 529 and 530 after their fix checks; 531 after
   LEDGER-CMDS-REVIEW's F1 and F2; 533; 532 after its F1, with the token and the `worker-start` environment.
5. **Monday 12-21, before the Tuesday reset:** the week's report with `docs/queue/week_report.py` (PR 529, fixed):
   the allowance from `list_events` (kind `rate_limit_event`) per record's `remote_session`, written as the file the
   script's head describes, one line per event; run as [`week-2026-12-21.md`](week-2026-12-21.md) §Commands says, over
   12-15 00:00 to 12-21 UTC, the records with `account: "max"`; name the sessions with no record.
6. **Clean-up, the owner only:** the disabled Pro task and branch `claude/usage-test`; on Max, the disabled tasks
   "start check (throwaway)" and the six "wt-pacs <ROW> (one-off, 12-16)" (they cannot push, N3).

**The owner's prompt for the local session:**

> Continue the worker-usage queue run locally. Start at `docs/queue/usage/max-session.md` on branch
> `claude/worker-usage` and do its §Pending in order, as fast as the rows allow. You may write the ledger
> (`claude/work-ledger`) for steps 1 and 3, run worker D or start one session per row, and push only what the rows and
> those steps name. Report after each row ends, in a few plain lines.

## Rules for this work

* `CLAUDE.md` applies. Push only where the owner's prompt says; never `main` or a release branch; never force; draft
  PRs only; author `dary-dc`, no trailers.
* Don't start §4 of the brief (effort, model, prompt, reading habits, the self-check, background waits), nor the
  message channel (§9, options 2 and 3).
* The repository is public: no host address, name or provider, no account email, no token.
* Correct the brief in place as you learn: measured or estimate, fixtures and their limits named.
* Before ending, update this file's §Pending and `docs/lines/coordination.md` §Resume.
