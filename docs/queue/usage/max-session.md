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

## Done locally, 12-16 02:14 to 03:15 UTC (the local session)

* **Steps 1 and 3:** the two fix checks queued (ledger `21517d7ad`); the ledger's settings got the fetch line (`19d39ec6c`).
* **Step 2:** worker D enabled (off since 12-12) and fired by hand once per due row, each claim seen within 2 minutes.
  All five done, no blocker:
  * WEEK-REPORT-FIX-REVIEW: `claude/week-report` fast-forwarded to `32703a4ab`.
  * LINE-DOCS-CLIENT-FIX-REVIEW: `claude/line-docs-client` fast-forwarded to `abab67a3d`. Its status file times a GitHub
    check "about 02:25"; the row ended 02:19.
  * SETTINGS-CAP-REVIEW: m1, merge 528 before 534.
  * HOST-CMD: `claude/host-cmd` `1b91d9d73`, PR 535.
  * HOST-CMD-REVIEW: M1, a hold with an empty heartbeat line is taken at once; M2, two tests missing.
* **Merged at the owner's word** ("U do the merges", 12-16 about 02:55):
  * PRs 528 and 534 into `main` (`d9edf6ba5`).
  * PR 529 into `claude/worker-usage` (`0b808d459`); this file's conflict resolved, keeping the newer handoff.
  * PRs 530 and 533 into `claude/release-v0` (`71550b59b`). The full gate was not run: on the local machine it stops at
    its prerequisites (the WASM client is unbuilt and its toolchain not installed there). Link check, personal paths,
    comment budget and `bash -n` passed.
  * PR 532 into `main` (`55f23d517`) after START-WORKER-FIX-REVIEW, its three tests passing. It is inert until §Owner of
    `docs/worker-start.md`: `ledger-push.yml` is not on the ledger and there is no token.
* **The adoption rows:** 14 rows queued at the owner's word (ledger `96869508e`), briefs in the queue file's §The
  adoption rows. The worker prompt as it runs today is copied to `docs/queue/usage/worker-prompt.txt` on the ledger.
* **Done by 03:05:**
  * START-WORKER-FIX (`3132c5743`) and its review: no blocker; m1, m2 are test gaps.
  * LINE-DOCS-PROPOSALS: 142 397 to 4 150 bytes in three minutes, PR 537. Read its review with that speed in mind.

## Pending, in order: for the next coordinating session

Which usage changes are in effect, 12-16 03:15: the token record (`main`, ledger); the output cap only for sessions that
start on `main`; the short `client.md` (`claude/release-v0`). Not in effect: N6's commands and N7's short gate (until
step 2), N3 (step 4), N8, N2, and §4 of the brief. Nothing is measured yet: Monday's report is the first reading.

1. **The night rows run themselves.** Worker D is on, with its push trigger and the 04:15 fallback. The chains:
   * CMDS-FIX, then CMDS-FIX-REVIEW (merges `claude/host-cmd` into the ledger, closing 531 and 535), then WORKER-PROMPT
     and WORKER-PROMPT-REVIEW (merges).
   * LINE-DOCS-PROPOSALS-REVIEW, and LINE-DOCS-RELEASE and LINE-DOCS-COORD each with its review (merges).
   * LINE-SIZE-CHECK and its review, after both release-side reviews.

   Read `DONE.log` and each status file. A stalled row is taken over by the next worker; a blocked row needs a
   decision. The owner (12-16): starting rows is not the coordinator's job; the push trigger does it.
2. **Apply the new worker prompt** after WORKER-PROMPT-REVIEW ends with no blocker, not overnight. Use `RemoteTrigger`
   `update` on D (`trig_01CpA9SUS9qTvrEeUHL845RT`): the prompt is in `job_config.ccr.events` and `session_request.events`,
   and the new text is `docs/queue/usage/worker-prompt.txt` on the ledger. Read the first two rows run under it.
3. **The output cap on the ledger:** `"bashOutputMaxChars": 10000` in the ledger's `.claude/settings.json`, where
   push-started workers begin; `main` has it. The SETTINGS-CAP brief leaves this to the owner: ask.
4. **N3 live, the owner's:** `docs/worker-start.md` §Owner steps 1 and 2 (the task and its API token; the GitHub
   environment `worker-start` with `ROUTINE_TOKEN` and `ROUTINE_ID`). Then put `ledger-push.yml` on the ledger and run
   `start_check.sh`, then the live checks. Then the owner removes D's push trigger on the task's page; the tool cannot.
   START-WORKER-FIX-REVIEW's m1 and m2 (test gaps) can be one small row before that.
5. **N8, the owner's:** `/context` in a fresh session, then remove what workers don't use from D's connectors (it
   carries `Claude_Code_Remote`).
6. **N2:** the owner's word on the row's own plan in the procedure.
7. **Monday 12-21, before the Tuesday reset:** the week's report with `docs/queue/week_report.py`. Write the allowance
   from `list_events` (kind `rate_limit_event`) per record's `remote_session`, as the file the script's head describes,
   one line per event. Run it as [`week-2026-12-21.md`](week-2026-12-21.md) §Commands says, over 12-15 00:00 to 12-21
   UTC, on the records with `account: "max"`; name the sessions with no record. Then next week's order, including which
   of §4 goes first.
8. **Clean-up, the owner only:** the disabled Pro task and branch `claude/usage-test`; on Max, the disabled tasks
   "start check (throwaway)" and the six "wt-pacs <ROW> (one-off, 12-16)".

**The owner's prompt for the next session:**

> Continue the worker-usage work. Start at `docs/queue/usage/max-session.md` on branch `claude/worker-usage` and do its
> §Pending in order. You may write the ledger (`claude/work-ledger`), apply the worker prompt to worker D when its
> review has passed, and merge what the rows have reviewed; never force. Report after each step in a few plain lines.

## Rules for this work

* `CLAUDE.md` applies. Push only where the owner's prompt says; never `main` or a release branch; never force; draft
  PRs only; author `dary-dc`, no trailers.
* Don't start §4 of the brief (effort, model, prompt, reading habits, the self-check, background waits), nor the
  message channel (§9, options 2 and 3).
* The repository is public: no host address, name or provider, no account email, no token.
* Correct the brief in place as you learn: measured or estimate, fixtures and their limits named.
* Before ending, update this file's §Pending and `docs/lines/coordination.md` §Resume.
