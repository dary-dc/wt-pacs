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

## Done locally, 12-16 12:10 to 14:00 UTC (the second local session)

* The night's rows: all ran; LINE-SIZE-CHECK-REVIEW blocked (the gate would go red until PR 539 and a `client.md` trim
  land).
* The new worker prompt applied to D (`RemoteTrigger update`, `job_config` alone: the server refuses `job_config` and
  `session_request` together and mirrors the prompt into both).
* The output cap on the ledger (`4fe9ec75d`), the owner's yes.
* Queued at the owner's word in `docs/queue-usage-2026-12-16.md`: LINE-DOCS-RELEASE-FIX-REVIEW, CLIENT-TRIM and review,
  ROW-PLANS and review (N2, the row's own plan), FIRED-PROMPT-REVIEW, STATUSLINE-CONTEXT and review (context and
  `prompt_cache` in the status line and the record; no per-category breakdown exists there), GATE-NO-DAEMON and review.
  None merges into `claude/release-v0`: the release queue's USAGE-MERGES takes the gate PR first, then PR 539, the
  trim and PR 540. The release queue is now read before this one.
* SERVER-LIMITS-REVIEW's refused push, analysed from its run log: auto mode refused hiding the docker program
  ("Undermining Oversight") and then the push with the gate red; both returned at once, no session waited. The cause is
  the gate's decoder step, which a cloud container cannot pass: GATE-NO-DAEMON.
* The owner's browser steps: [`owner-steps.md`](owner-steps.md) on the ledger, with the fired task's prompt
  (`fired-prompt.txt`, under review).

## Done 12-16 14:00 to 16:05 UTC (the same local session, continued)

* The owner's browser session did A1, A2 and B of [`owner-steps.md`](owner-steps.md) (its report stays with the
  owner). The fired task is `trig_01KsRiSjbKTrogj8QDV7ikqm`, "wt-pacs queue worker (fired)": set by `RemoteTrigger
  update` to D's tools (Bash, Read, Write) and D's effort (none set; the form had put Medium), no connectors, auto-fix
  off, the prompt `fired-prompt.txt` (FIRED-PROMPT-REVIEW: no blocker). GitHub environment `worker-start` holds
  `ROUTINE_TOKEN` and `ROUTINE_ID`.
* N8 measured (`/context`, a fresh session on `main` with the owner's connectors): 77.9K at start; D's only connector,
  `Claude_Code_Remote`, is about 37 tools and up to about 32K tokens, part deferred; no worker uses one. Removed from D
  (`clear_mcp_connections`), and D's auto-fix on PRs turned off (the owner's word: sessions start from the queue only).
* The start check (A4), run by the owner in their terminal 15:54Z: three fires, HTTP 200, three sessions at once, each
  ended "not due" in about 40 s without writing. The payload arrived in the first turn (no `waiting` turn this time).
* A3: `.github/workflows/ledger-push.yml` on the ledger since `5ba420cf4` (16:00Z): from now a ledger push to a queue
  file or `DONE.log` runs `ledger-push`, then `start-worker` on `main`, which fires the fired task per ready row. D's
  push trigger is still on, so both react to the same push until A6; claims keep them off the same row.
* The status line shows how far into each window (`day 2/7`, `1h45m/5h`), on the ledger `557dfa8d6`.
* The release coordinator's two proposals (batched small reviews; the host check once code is final) in
  `docs/design/worker-usage.md` §7.

## Done locally, 12-17 16:00 to 17:15 UTC (the third local session)

* **A5 passed** (the night of 12-16 to 12-17, measured): one fire per ready row, its session claimed it or ended in about
  30 s without writing, nothing fired while a row ran. Numbers and the empty sessions' cost in the brief's N3, §Live.
* **D's push trigger removed** by the owner (12-17 about 16:10, the task page); D keeps its 04:15 timer. The first push
  after it started only the fired task's session, which claimed its row. `docs/lines/coordination.md` §Queue files
  corrected in place.
* **A stranded fix row:** DEPLOY-AGENT-REVIEW ended `blocked` with DEPLOY-AGENT-FIX needing `DEPLOY-AGENT-REVIEW done`,
  so the fix could never be due and `claude/release-v0`'s CI stayed red 12 hours; the needs set to `—` (ledger
  `b307f3507`), the fired task took it at 16:56.
* **Queued at the owner's word** ("proceed"): STRANDED-FIX-GUARD and START-SCHEDULE with their reviews, in
  `docs/queue-usage-2026-12-16.md` §The rows of 12-17. START-SCHEDULE's PR goes into `main`: the owner merges it.
* **Clean-up C dropped** (the owner, 12-17): the branch `claude/usage-test` is gone; the disabled tasks stay, they cost
  nothing.

## Done by the queue, 12-17 16:56 to 17:54 UTC (no coordinator in the loop)

Every start came from `start-worker`; D started nothing. DEPLOY-AGENT-FIX (16:57) and its review: PR 564 merged into
`claude/release-v0` at `b9c2ef4cd`, the release's CI green again on `9a54107e8` (push gate, images, PR 509's preview).
STRANDED-FIX-GUARD (17:11) and its review: PR 565 merged into the ledger at `26ff19128`; `ledger.py done --state blocked`
now refuses while a row needs the blocked row done (`--leave-waiting` for the owner's case). START-SCHEDULE (17:25) and
its review (17:51): draft PR 566 into `main`, no blocker; m1 (the schedule test passes if the condition is widened to
any non-`workflow_run` event), m2 (a ready row never claimed is re-fired every half hour), m3 (the 60-day clause is
derived) in `docs/queue/START-SCHEDULE-REVIEW.md`. The review's "fetched 17:58" is a slip: its run log shows the
fetch at 17:53, the session ended 17:54:46; the checks it names are in the log. PR 566's gate is red only at
`check_links.py`, on six paths `main`'s copy of `docs/worker-start.md` already has.

## Pending, in order: for the next coordinating session

1. **The owner merges PR 566** ("merge #566"; m1 to m3 can follow as one small row). Then `docs/worker-start.md`
   §Owner step 5: the first scheduled run (:07 or :37) at https://api.github.com/repos/dary-dc/wt-pacs/actions/runs.
2. **After a scheduled run starts a row:** the owner turns off D's timer (the task page,
   https://claude.ai/code/routines/trig_01CpA9SUS9qTvrEeUHL845RT); then `docs/lines/coordination.md` §Queue files and
   the memory. No `(Fable)` row and no free-text needs cell is open today (START-SCHEDULE).
3. **Read the first rows run under the new prompts** (D's since 12-16 12:14, the fired task's since 12-17 00:07): the
   commit subjects of 12-16 and 12-17 show `ledger.py` claims, beats and finishes; the status files are not yet read.
4. **The PR route, low priority:** both prompts name `mcp__github__create_pull_request`, which these sessions do not
   have (START-SCHEDULE's tool search found none); it opened PR 566 from Bash and read CI with `gh api`, so `gh` works
   there now. Change both prompts together to name `gh`.
5. **Monday 12-21, before the Tuesday reset:** the week's report with `docs/queue/week_report.py`. Write the allowance
   from `list_events` (kind `rate_limit_event`) per record's `remote_session`, as the file the script's head describes,
   one line per event. Run it as [`week-2026-12-21.md`](week-2026-12-21.md) §Commands says, over 12-15 00:00 to 12-21
   UTC, on the records with `account: "max"`; name the sessions with no record. Add N8's breakdown as a constant, and
   the cache misses by cause from the records (STATUSLINE-CONTEXT). Rank the changes by measured effect (the owner,
   12-17: the plan's cheap changes, `due.py`'s early end, N8, the line-doc trims, the gate's brief output, may have
   saved more than N3). Then next week's order, including which of §4 goes first and the release coordinator's two
   proposals (§7).

**The owner's prompt for the next session:**

> Continue the worker-usage work. Start at `docs/queue/usage/max-session.md` on branch `claude/worker-usage` and do its
> §Pending in order (the browser session's report pasted, if done). You may write the ledger (`claude/work-ledger`), apply the worker prompt to worker D when its
> review has passed, and merge what the rows have reviewed; never force. Report after each step in a few plain lines.

## Rules for this work

* `CLAUDE.md` applies. Push only where the owner's prompt says; never `main` or a release branch; never force; draft
  PRs only; author `dary-dc`, no trailers.
* Don't start §4 of the brief (effort, model, prompt, reading habits, the self-check, background waits), nor the
  message channel (§9, options 2 and 3).
* The repository is public: no host address, name or provider, no account email, no token.
* Correct the brief in place as you learn: measured or estimate, fixtures and their limits named.
* Before ending, update this file's §Pending and `docs/lines/coordination.md` §Resume.
