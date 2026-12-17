# Worker usage: measure the week, start only ready rows, script the repeated steps

A proposal (2026-12-15), and the brief for the Claude Code session that tests and builds it. It unifies two drafts:

* [`plans-and-starts.md`](plans-and-starts.md) (`claude/work-ledger` `da543e44`): plans first, and worker sessions
  started on GitHub only when a row is ready. It stays the full text of its own design; this file adds checks and two
  guards to it.
* *worker-cost* (a chat brief of 2026-12-14, never committed): cuts to what a worker reads and how many steps it spends.
  This file replaces it.

It continues [`queue-lean.md`](queue-lean.md). Nothing in the workers, their prompt, the procedure, the settings or the
workflows changes until the owner says so. `CLAUDE.md` applies to every step: drafts only, never merge, push only your
own branch, `git pull --rebase` before each push, author `dary-dc` with no trailers, a public repository, every new test
mutated.

Numbers are **measured** (with the command, in appendix B) or an **estimate** (with its assumptions).

## The split

* **Now (this week):** changes that remove work or steps, add a check, or record something, without changing what a
  session decides. Each carries no risk to a result's quality, and each has a metric.
* **Later (next week or after):** changes to how a session reasons, or how much it reads before deciding. These can
  change results, so each is tested like code: interleaved against the current instructions, on rows a check can judge.
* **Not doing:** changes measured to cost more, or rejected for safety.

**What this week measures doesn't depend on token counts.** Every change is judged by what the ledger already counts
(sessions, rows, fix rounds, claims, commits, file sizes) and by the weekly allowance shown in the web app. Token counts
are a diagnostic, collected by a hook outside the session (N1). If they are missing or wrong, no decision here fails.

## 1. What the two drafts share

| subject | plans-and-starts | worker-cost | unified |
| --- | --- | --- | --- |
| sessions that start with nothing due | §2: two workflows; the decision runs on `main` and the token sits in an environment open only to `main` | one workflow on the work branch, with a repository secret | **§2's design**, with two guards added (N3). The worker-cost version is dropped: any session could edit a workflow on the work branch and read the secret |
| waiting on lab-host jobs | next week: a background wait, so no turns are spent polling | pin the 1-hour cache and keep waits under it | **both:** the cache setting (N5) and a blocking host-job command (N6) now; the background wait later, because it changes how a session runs |
| measuring | empty starts a day, from the run history; sessions per line; blockers by group | a usage line written by the session | **ledger counts and the allowance**, with token records written by a hook and not by the session (N1) |
| line docs | each line's plan goes in `docs/lines/<line>.md` §Plan | shrink line docs to their own rule | **both, reconciled** (N4): §Plan at the top and bounded; the finished-work log leaves the file |
| changes that alter how a session works | next week: the builder's self-check, only the next step queued | effort, Sonnet for bookkeeping, a prompt audit, reading habits | **all later**, tested interleaved (§4) |

Only in plans-and-starts: plans first (N2), and the names section (queue worker D renamed, E paused, then deleted).
Only in worker-cost: commands for repeated procedures (N6), a brief gate (N7), a cap on command output (N5), and the
start-load check (N8).

## 2. Checks of plans-and-starts

| its claim | check |
| --- | --- |
| 186 rows: 60 work, 60 reviews, 33 fixes, 33 fix reviews | **holds**: 186 distinct rows in `DONE.log` (193 lines: 185 done and 8 blocked; 7 extra lines repeat 5 rows). **Correct the period**: `DONE.log` begins 2026-12-10 14:30 UTC, so this is 12-10 to 12-12, about two and a quarter days, not 12-06 to 12-13 |
| two sessions in three check or fix | holds: 126 of 186 |
| 12-11: about 110 pushes that start a session, against 91 rows done | holds: 117 commits changed a queue file or `DONE.log`; 91 rows done |
| EXACT-BEHIND-FILL took 8 sessions | holds: 8 status files with that prefix finished 12-06 to 12-13 |
| a session's start costs 25 000 to 30 000 tokens | an estimate; N1's hook records it for every session, empty ones included |
| `workflow_run` runs only from the default branch, its `GITHUB_REF` is the default branch, and it can read secrets | holds (GitHub docs, events that trigger workflows). The same section warns that running untrusted code there risks cache poisoning and leaked secrets: see N3's guards |
| fire text reaches the session wrapped in `<routine-fire-payload>`, and the prompt must opt in | holds (Claude Code docs, scheduled tasks §API trigger) |
| 30 starts an hour per task, 100 an hour per account | holds: 30 an hour per task, shared by **Run now** and API fires; 100 API fires an hour per account. Over the limit, the call fails |
| one task runs two sessions at once | unverified, rightly. The docs also name an account limit on "tasks Claude can work on at the same time"; the build checks both |
| the fire endpoint needs the beta header | the scheduled-tasks page says so; the API reference now accepts requests with or without it. Send it |

**Not in the draft, and needed:** a start request that fails can still have started a session. The fire endpoint has no
idempotency key: each successful request makes a new session, and a retried request makes several (Claude Platform
docs, routines fire). A timeout or an error doesn't prove that nothing started. N3's second guard covers this.

## 3. Now

### N1. Measure the week, mostly without tokens

The constraint is the **weekly allowance**. The week's limit stopped every cloud run from 12-04 about 19:30 to 12-05
15:45 UTC (coordination §The pause), and there has been no worker push since 12-12 20:30 UTC. **The target metric is the
share of the weekly allowance spent per work row delivered, with its reviews and fixes.** Today a work row takes 3.1
sessions (186 / 60).

**Core measures** (token-free):

| measure | source | judges |
| --- | --- | --- |
| weekly allowance used, % | the worker sessions' `rate_limit_event`s, read with `list_events` on the Max account (below; the status line does not run in cloud sessions); otherwise the owner's daily reading of claude.ai/settings/usage | everything, as the bottom line |
| sessions started a day, and how many ended "nothing due", "busy" or "stalled" | N1's hook records (below), or the task's run history if the hook is not in yet | N3 |
| sessions per work row; fix rounds per work row; blockers by group | `DONE.log`, status files, the reviews | N2 |
| duplicate claims, and ledger commits per row | `git log` on `claude/work-ledger` | N6 |
| line file sizes; gate output bytes per run | `git cat-file -s`; the saved gate logs | N4, N7 |
| host-lock commits; host jobs submitted and answered | `git log` on `HOST-LOCK.md`, `lab-host/jobs`, `lab-host/results` | N6 |

**Diagnostic: a token record per session, written by a hook.** This needs no prompt change and no model step.

* **What:** a `Stop` hook in the repository's `.claude/settings.json` runs `docs/queue/usage_hook.py` when a session
  ends a turn. The script reads the session's transcript with `docs/queue/usage.py` and writes
  `sessions/<UTC date>/<session id>.json` to a separate branch, `claude/usage`. It builds that commit in a private index,
  so the session's working tree, index and branch are untouched, then pushes, retrying a rejected push after a fetch.
  It always exits 0.
* **What each record holds:** requests; reads; 5-minute and 1-hour writes; output; **start load**, which is the first
  request's whole prompt (system prompt, tools, `CLAUDE.md` and the task's prompt) and answers N8 for every session;
  peak context; misses by cause (`idle>5m`, `idle>1h`, `prefix changed`); waits over 5 minutes; compactions; an estimate
  at list price; and the session's branch.
* **The allowance rides along.** Claude Code hands every status line the account's 7-day and 5-hour use
  (`rate_limits.seven_day.used_percentage` and `five_hour`, with reset times), and running one costs no model call.
  `docs/queue/statusline_usage.py`, set as the repository's `statusLine`, prints them and leaves the latest reading in
  a snapshot file. The hook adds it to the record when it is under two hours old. That puts the allowance in the same
  report as everything else, as a time series, with no step by the owner.
  * **Per account.** A reading covers every session of its own account and nothing else. The owner uses two accounts.
    The **Max** account runs this repository's workers and is the one measured. A **Pro** account does other things.
    So every record carries `account`, from the environment variable `USAGE_ACCOUNT`, and the report uses only
    `max` readings and records. The owner sets `USAGE_ACCOUNT=max` in the variables of the cloud environment the
    workers use. Where a local session runs on the Max account, the same goes in that configuration's settings,
    `{"env": {"USAGE_ACCOUNT": "max"}}`. A record without it is reported as unknown and kept out of the allowance.
  * **Cloud sessions are what count.** Most work runs there by the repository's policy. Local sessions are only
    coordination and work that needs a particular device. Whether status lines run in cloud sessions is **not
    documented: check it first** (§8). If they don't, there is no automatic reading of the workers' own sessions. The
    readings then come from local Max sessions while one is open (the reading is account-wide, so it still covers the
    workers), and the owner's daily look at the web app, written into the report, fills the gaps.
  * *Checked 12-15* (one Pro cloud session; measured): **the status line does not run in a cloud session.** With
    `refreshInterval: 60`, six requests and a 70-second wait, its command never ran (a marker it appends was never
    written), so `allowance` is `null` in every cloud record. **The same readings are in the session's event stream:**
    each request emits a `rate_limit_event` whose `unifiedWindows.seven_day.utilization` and `five_hour.utilization`
    are the account's use as a fraction (0.11, and 0.21 to 0.24, in the test session), with `resetsAt` in epoch
    seconds. A session of the same account reads them with the `list_events` tool (kind `rate_limit_event`), worker
    sessions included. They are not in the transcript, so the hook cannot add them. **So the allowance series comes
    from one reading step**, in the week's report session on the Max account (or the daily coordination check), over
    the period's worker sessions, and the status line serves local sessions only.
  * *Checked 12-15 on the Max account* (measured, this session and the last two worker sessions): **the week reads
    after the fact, with nothing daily.** `list_sessions` does not list sessions a task started (its documentation
    says so; worker E's 12-12 session was missing from a page reaching back to 10-30), but `get_session` and
    `list_events` reach them by id. The ids come from the records' `remote_session` (`cse_…`; the same id with the
    prefix `session_` is accepted) and, for each task's newest run only, from its `last_run`. So Monday's report
    calls `list_events` (kind `rate_limit_event`) once per `max` record. Worker E's and worker D's 12-12 sessions gave
    92% and 94% (7-day), 42% and 11% (5-hour). *Limits:* on Max a session emitted one or two events, not one per
    request as on Pro (this session: two in its first 10 minutes of tool calls, the second when the 5-hour use moved
    from 0 to 1%), so a session gives a reading near its start, not a series within it; a session with no record has no id to read
    unless it is a task's newest run.
* **It covers empty starts too,** since every session stops at least once. That gives the "nothing due" count and its
  cost without a daily note.
* **Why a separate branch:** the ledger's push trigger (and N3's) never sees it, and it never contends with a worker's
  rebase.
* **The settings entry** (on the branch sessions start from; the owner merges it):

  ```json
  {
    "statusLine": {"type": "command", "refreshInterval": 60, "command":
      "cd \"$CLAUDE_PROJECT_DIR\" && f=/tmp/statusline_usage.py && git show ${USAGE_SCRIPTS_REF:-origin/claude/work-ledger}:docs/queue/statusline_usage.py > $f && python3 -I $f"},
    "hooks": {
      "Stop": [{"hooks": [{"type": "command", "timeout": 60, "command":
        "cd \"$CLAUDE_PROJECT_DIR\" && d=$(mktemp -d) && r=${USAGE_SCRIPTS_REF:-origin/claude/work-ledger} && git show $r:docs/queue/usage.py > $d/usage.py && git show $r:docs/queue/usage_hook.py > $d/usage_hook.py && python3 -I $d/usage_hook.py; exit 0"}]}]
    }
  }
  ```

  The scripts come from the ledger, the same way `due.py` does, so they change without a settings merge.
  *On 12-15* the scripts and this file went onto `claude/work-ledger` (`ed617021f`), where a push-started worker
  begins. A worker started by its schedule begins on `main` (worker E, 12-12), which does not have them yet.
  *Checked 12-16* (measured, one Sonnet session started on `claude/work-ledger` in the workers' environment): its
  record landed on `claude/usage` with `account: "max"`, 2 requests, `remote_session` its own id, author `dary-dc`.
  `USAGE_SCRIPTS_REF` points them at another ref while testing (`origin/claude/worker-usage`).
* **Tested here:** `usage_test.py` on a hand-built transcript and on two real ones (below); `usage_hook_test.py` on a
  throwaway origin: the record lands on `claude/usage`, a second session extends the branch, the commit's author is
  `dary-dc`, the working tree and index are unchanged, and bad input writes nothing. `usage_mutants.py` breaks the three
  scripts 17 ways, one at a time in a copy: all 17 fail a test (measured 12-15).
* **Checked on real transcripts** (12-15, Claude Code 2.1.348, the Pro account; measured):
  * `claude -p "Reply with ok" --output-format json`: 1 request; input 2, read 13 997, 1-hour write 10 378, output 4,
    equal to the run's `usage`; the list price, $0.0859, equal to its `total_cost_usd`.
  * A `-p` run with Bash, Read and one subagent: 6 requests, 2 of them the subagent's, which writes the 5-minute cache;
    input 12, read 104 222, writes 15 589 (5m) and 9 934 (1h), output 594, $0.1902, equal to the run's `modelUsage`.
    The run's `usage` counts the main chain only, and equals the main chain here.
  * 21 requests with `CLAUDE_CODE_TRANSCRIPT_LOCAL_GC=1`, a 257 000-token peak and a 1 MB transcript: read 2 711 512,
    1-hour write 241 637, output 2 169, equal to `modelUsage`; no entry dropped. *Limit:* one run of one size. The
    variable is in the binary only as a name, and what starts its collection is not documented, so a longer session
    could still lose early entries, and the record would then undercount without saying so. Each transcript also ends,
    at the process's exit, with a `cost-state` line holding its cumulative `modelUsage`: a check against it is possible,
    not built.
  * An interactive cloud session writes one transcript line per content block, each repeating its request's final
    usage (20 lines, 13 requests); `usage.py` counts each request once.
  * The second run and the interactive one are scrubbed into `docs/queue/usage_fixture/` (token fields, entry types and
    times; no content) and tested in `usage_test.py`.
* **The hook in a cloud session** (12-15, measured): run by hand here, and as the `Stop` hook of a second session
  started on this branch. Both records landed on `claude/usage-test`, with `account: "pro"` from the environment's
  variables; the session's tree was untouched; a cloud session may push to a branch other than its own; one run took
  2.4 s. *Found and fixed:* a cloud session's git identity is not the repository's, so the hook commits as `dary-dc`.
  *Also found:* a `.claude/settings.json` committed during a running session set its `env` in that session (here
  `USAGE_BRANCH=claude/usage-test`), and the hook test inherited it; the test now clears `USAGE_BRANCH` too.
* **"Start load" undercounts in a cloud session** (measured, two sessions). The test session (Sonnet) held 50 589 tokens
  at its first request and 82 020 at its second, after a 100-byte tool result: tools that connect after the first
  request entered the prompt and moved the cached prefix, and the record lists that as a `prefix changed` miss (12 470
  tokens not read, 43 901 written). This session's own first request (Opus) held 77 759. For N8, read the second
  request too; both are in the record (`start_load`, and the first entry of `misses`).
* **Don't use OpenTelemetry instead.** A repository can't turn it on, and it has been reported to undercount 1-hour
  cache writes.

**Calibration (optional).** The plan's weighting of cache reads, writes and output isn't published, and community
analyses disagree on whether reads count. With the allowance readings and the records' token sums between them, fit
one to the other at the week's end. Report it as an estimate. It ranks the levers for next week: if reads count little, cutting
sessions, writes and output matters more than trimming what is re-read.

**The week's report** (`docs/queue/week_report.py`, built 12-16 on `claude/week-report`): run Monday before the Tuesday reset, and commit it as
`docs/queue/usage/week-<date>.md`. It holds: the core measures before and after each change; the allowance per work row;
from the token records, the median and p90 per session kind, start load, misses by cause, and the ten most expensive
sessions with their largest part. It names its fixtures: the period, the counts, and which sessions had no record.
*As built* (measured 12-16: it reproduces the baseline column of `week-2026-12-21.md`; 11 mutants, all caught): the
allowance per work row is the last 7-day reading over the work rows, given only for a period that starts at the weekly
reset; a session's kind is its model, the records holding nothing else that sorts them; how a session ended ("nothing
due") is not in the records; a session with no record is named only when the allowance file has a reading for it.

### N2. Plans first (plans-and-starts §1, unchanged)

A line opens with a plan worked out in the owner's design session. It has five items: the question, what is already
decided, options simplest first, what rules each out, and how it is checked. A blind review checks the plan, and no
row is queued for a line that is not open. Each row's brief opens with its own short plan.

* **Result quality:** adds checks, removes none. The trade is throughput: lines wait on the owner.
* **Effect, estimate:** about 21 of about 45 blockers in the reviews that led to a fix were the kind a plan catches. A
  fix and its review are avoided only when all of a review's blockers are of that kind. So this saves up to about a
  fifth of all sessions: an upper bound of 21 fixes and 21 fix reviews, 42 of 186. That may be the largest saving here,
  because it removes whole sessions.
* **To settle:** the row's own plan changes what a worker reads and checks, much like the builder's self-check, which
  the draft puts later. This file keeps the row plan now, because it is additive and carries the line plan, and leaves
  the self-check for later.
* **Metric:** sessions per line, options dropped at the plan stage, fix rounds per row, blockers by group. Before
  (12-10 to 12-12) and after. Not measured, since it is a before-and-after comparison.

### N3. Worker sessions started only when a row is ready (plans-and-starts §2, with two guards)

The design as written:

* `ledger-push.yml` on the work branch does nothing but mark the push.
* `start-worker.yml` on `main` runs on `workflow_run`. Its job `ready` has no secrets and runs `due.py`. Its job
  `start`, in environment `worker-start`, fires the queue worker for each listed row, with at most 2 running, and waits
  up to 10 minutes for the claim.
* The backup timer stays. The push trigger goes once the checks pass (*done 12-17*, below).

Added:

1. **Only the real push may start anything.** `start` runs only if all three hold:
   `github.event.workflow_run.event == 'push'`, `github.event.workflow_run.head_branch == 'claude/work-ledger'`, and
   `github.event.workflow_run.head_repository.full_name == github.repository`. Otherwise, a fork's pull request
   carrying a workflow named `ledger-push` could complete and trigger `start-worker.yml` with the environment's token.
   That is this file's reasoning from GitHub's warning, not a case GitHub names. Also, `ready` gets
   `permissions: contents: read`, uses no `actions/cache`, and passes only row names, which `start` checks against
   `^[A-Z][A-Z0-9-]+$`.
2. **No blind retries.** A start request that times out or errors may still have started a session, so `start` never
   simply calls again. One POST per row. After a failure, wait for the row's claim on the work branch. Fire again only if
   no claim appears within the 10 minutes, and at most once. A plain `curl --retry` would start two sessions on one row;
   *Corrected 12-15:* this read "`DONE.log` already lists 5 rows two or three times"; those were rows blocked and later
   done, and the baseline period has no duplicate claim. The guard stands on the docs' no-idempotency statement alone.

**Result quality:** none. **Metric:** sessions ending "nothing due" a day, before and after (from N1).

**Checked 12-15 on the Pro account** (measured: one throwaway task with no schedule, fired twice within a second by the
`fire_trigger` tool with the texts `TEST-ROW-A` and `TEST-ROW-B`; the task is disabled, not deleted, §7):

* **One task runs two sessions at once.** Each fire made its own session; their 90-second commands ran 21:55:10 to
  21:56:40 and 21:55:11 to 21:56:41 UTC.
* **The fire text does not reach the first turn.** It arrives as a second user message, `<routine-fire-payload>` with a
  note to treat it as data, queued behind the task's prompt. The session runs the whole prompt once without it, then a
  second turn with it: one session answered "payload: none", then "payload: TEST-ROW-B". A worker prompt that says
  "when a payload names a row, take that row only" would run the ordinary procedure first and take a row of its own
  choosing. **So the fired task needs its own prompt:** "If this message carries no `<routine-fire-payload>`, reply
  `waiting` and end the turn; the row arrives as the next message." The backup timer stays a separate task with
  today's prompt. The empty first turn costs one request on a cached prefix: 41 500 tokens read and about 10 000
  written in the test.
* **Not checked here, so checked on Max by the owner:** the fire endpoint with its token (the API trigger), which may
  deliver the text differently from `fire_trigger`; the account's concurrent-session limit; 30 starts an hour.

**Checked 12-16 on the Max account** (measured: a throwaway task "start check (throwaway)" in the workers'
environment, fresh session per fire, no schedule, no connectors, fired three times within 3 seconds by `fire_trigger`
with `TEST-ROW-A`, `-B` and `-C`, each once; the task is disabled, not deleted, so its three sessions stay readable):

* **Three run at once on Max.** Fired 23:58:24, :25 and :26 UTC; the first 90-second commands ran 23:58:28 to
  23:59:58, 23:58:29 to 23:59:59 and 23:58:30 to 00:00:00. None waited or failed, so the account's limit on sessions
  running at once is at least three; it was not pushed further.
* **The payload arrives as a second turn, as on Pro.** Each session answered "payload: none" and ran the whole prompt,
  then took the payload as its next message and ran it again ("payload: TEST-ROW-A", and so on). So N3's fired task
  needs its own prompt that waits for the payload, as above. The first turn's first request read 29 155 to 32 613
  tokens and wrote 9 918 to 13 369 to the 1-hour cache.
* **Still not checked:** the fire endpoint with its token (START-WORKER's first run, with `start_check.sh`), and 30
  starts an hour.
* **A session started by another session cannot be a worker** (12-16, measured once): its prompt arrives as a message
  from a peer session, to be treated as data, and auto mode blocked its first command (`printenv`), leaving it waiting
  for an approval nobody gives. A task's own prompt runs (the three sessions above). So START-WORKER fires a task; it
  never starts a session with `create_session`.
* **A task a session creates cannot push** (12-16, measured: six one-off row tasks made with `create_trigger`, one
  per ready row of `docs/queue-usage-2026-12-16.md`, fired at once). `create_trigger` takes no repository and, from a
  session, no connector, so each session read the public repository but every push was refused (HTTP 403); a seventh,
  told to attach the repository itself, had no tool to do it. Each ended blocked within a minute, nothing pushed, at
  $0.15 to $0.39 list each. A session also may not fire or enable a task the owner made (`fire_trigger`: "Agents can
  only fire routines they created"). So **per-row dispatch by a session**, never weighed before (`queue-lean.md` §4
  weighed timers, push-fired workers and a worker firing the next), needs the owner to add the repository to each task
  it fires; START-WORKER (Actions firing an owner-made task with its token) has no such limit.
* **A session started with `create_session` can be a worker** (12-16, measured on 11 rows): with the repository as its
  source and the row in `append_system_prompt` (`docs/queue/usage/row-session-prompt.txt`), each claimed within a
  minute, pushed, and messaged its parent at the end; 11 rows and reviews ran in 01:24 to 01:54 UTC. But auto mode
  stopped each start until the owner approved that one call. **Its cost is the coordinator's:** the dispatching session
  reached 410 000 tokens of context and $13.33 at list price (46.5 M cache reads), since each wake re-reads it all.
  So the start belongs to something with no model in it (START-WORKER, or D on a push), and the coordinator plans.

**On the Max account,** this check and the rest of what only Max can reach are a session's steps, in
[`docs/queue/usage/max-session.md`](../queue/usage/max-session.md).

**Live, 12-16 21:00 to 12-17 05:00 UTC (measured, one night, with D's push trigger still on beside it):** `start-worker`
ran after every ledger push; its `start` job ran 5 times, each for a ready row, and was skipped the 7 times no row was
ready, including while a row ran. Each fired session claimed its row or ended in about 30 s without writing. D's push
trigger reached each push 30 to 60 s before Actions did, so D took 3 of the 5 rows and both routes started a session
for each; D also started one on every queue push with nothing ready (three at 04:36). Sessions that did nothing in that
window: 8 (5 D, 3 fired). The two records read (`claude/usage`): 43 559 and 47 807 tokens of start load, $0.11 and
$0.15 at list price; DEPLOY-AGENT-REVIEW, a review row the same night, $1.68. The owner removed D's push trigger 12-17; the first push
after it started one session, the fired task's, which claimed its row. *Derived, not measured:* N3's return is those
empty sessions, smaller than it would have been because `due.py`'s early end (12-12) and N8 had already made an empty
start cheap; the week's count before and after is the week report's (§10).

**What a push cannot start (12-17):** a row whose not-before passes with no push after it (DEPLOY-AGENT, due 03:00, the
last push 01:03, taken by D's timer at 04:16), a stalled row, a `(Fable)` row, a needs cell naming no row. D's 04:15
timer starts these until START-SCHEDULE (`docs/queue-usage-2026-12-16.md` on the ledger) runs `start-worker` every 30
minutes on GitHub, where a check costs no Claude usage; then the timer goes.

### N4. Line docs back to their own rule, with the plan on top

**Measured:** `docs/lines/client.md` on `claude/release-v0` is 111 963 bytes, about 28 000 tokens. It was 8 955 bytes on
12-01. Its §In flight is about 79 000 bytes of finished work, and 149 commits other than merges touched it since 12-01 00:00 (*corrected 12-15*: read 146).
`release.md` is 64 871 bytes, `transport.md` 28 296 and `coordination.md` (ledger) 82 678 (83 426 at `da543e44`).
*Added 12-15:* `proposals.md` is the largest, 142 397 bytes. `CLAUDE.md` has every agent read its line doc
before working and update it before ending.

* **Change:** each line file keeps, in order: §Plan (N2, under about 4 KB), Goal, One view, In flight (only what is in
  flight), PRs, Owed runs, Waits for the owner, and Pointers. Finished entries leave the file; git keeps them, or a
  dated archive does. Start with `client.md`. `scripts/gate.sh` gets a size check per line file of about 12 KB.
* **Guard:** a map with one line per removed entry: "done at <commit or PR>" or "moved to <file>". A review row by
  another session checks it: no open item lost.
* **Metric:** file sizes, and from the token records, client sessions' start-to-peak context.

### N5. Two settings in the same `.claude/settings.json`

* **`"promptCacheTtl": "1h"`:** the main conversation keeps the 1-hour cache even on usage credits. Within the plan it
  already has the hour. On credits, a wake-up after a wait otherwise rewrites the whole context instead of reading it.
  Keep every wait under about 50 minutes. **Decide by** the records' `idle>5m` misses.
* **`"bashOutputMaxChars": 10000`:** output past it is saved to a file, and the session gets a 2 000-character preview
  and the path (default 30 000; range 4 000 to 128 000). Nothing is lost. Check that sessions don't then read the files
  whole.
* **Result quality:** none.

### N6. Commands for the procedures workers repeat by hand

Each procedure below is several steps a session performs itself today: edit, commit, rebase, push, poll, retry. Every
step re-sends the whole conversation. A command does the same thing in one step, and does it the same way every time.
**Measured, since 12-06 00:00 UTC unless said** (*corrected 12-15*: the first counts were taken with bare dates, which
git reads at the time of day the command runs; appendix B):

| command | replaces | how often | also fixes |
| --- | --- | --- | --- |
| `ledger.py take [ROW]` | procedure steps 1 to 5: fetch, pick the first due row (`due.py`), write the claim, commit, rebase, push, and on a lost race try the next once. Prints the row's table line and brief | 522 claim commits (*corrected 12-15*: read "186", which is `DONE.log`'s rows) | duplicate claims: none in the baseline period (*corrected 12-15*: read "5 rows in `DONE.log` two or three times"; each of the five was blocked and later done, a resume, not a duplicate) |
| `ledger.py beat ROW "<resume>"` | a heartbeat: edit, commit, rebase, push | 1 496 heartbeat commits since 12-01 00:00 (*corrected 12-15*: read 1 213); in the baseline period, ledger commits per finished row median 3, p90 9 (read: median 4, p90 8, period not stated) | heartbeat times written by hand |
| `ledger.py changed ROW` | step 6's "at each push, fetch this file again and re-read the brief". Prints nothing if the row and its brief are unchanged since the claim, otherwise the difference | every push of every row | — |
| `ledger.py fix ROW --brief <file>` | a review appending `-FIX` and `-FIX-REVIEW` rows to the queue table in its format | 155 commits mention an append (*corrected 12-15*: read 92) | malformed rows |
| `ledger.py done ROW --state done\|blocked --result <file>` | step 7: status, result, `DONE.log` line, push | every row | a `DONE.log` line missing or doubled |
| `host.py hold ROW` / `host.py free ROW` | taking and freeing `HOST-LOCK.md`: pull, write, push, re-read on reject; heartbeats while held | 190 commits to `HOST-LOCK.md` | stale holds |
| `host.py run ROW <job>` | pushing a job to `lab-host/jobs`, polling `lab-host/results`, copying the answer to `docs/queue/<ROW>/`. Blocks up to 9 minutes per call and prints one line: done with its exit code, or still running | 76 jobs, 99 results | answers copied by hand |
| `ghrun.py wait <run>` | waiting on a GitHub Actions run and reading its conclusion | 57 status files name a run id | — (*checked 12-15, measured:* a cloud session reads a run's status and conclusion, its jobs' conclusions and a job's log with `gh api`) |

* **Effect, estimate:** each command saves 1 to 3 steps per use. The blocking `host.py run` saves the most: the owner's
  sample of three runs found waits to be about a quarter of a host row's turns (coordination §Resume 2026-12-12).
* **Guard:** same writes as by hand. `take`, `beat` and `done` are replayed like `due.py`: at the parent of every claim
  commit since 12-06, `take` must claim where the real claim did and refuse where a duplicate was rejected. `fix` is
  checked against the 92 real appends' table format. `host.py` is tested against a throwaway origin with fake
  `jobs/results` branches. Mutate each conflict check.
* **Procedure change:** steps 1 to 7 name the commands. The worker prompt says to use them.
* **Metric:** ledger commits per row; duplicate claims; host-lock commits per host row; from the token records,
  requests per row.

**More repeated procedures** (*added 12-15*, found the same way: commit subjects by kind, status-file fields, the
files a row's commits touch; measured on `claude/work-ledger` `da543e44` since 12-06 00:00 UTC, unless said):

| procedure | how often | command or change | guard |
| --- | --- | --- | --- |
| a time or session token written by hand, then corrected in a commit of its own ("the claim's time as stamped", "times from the date command", "session token corrected") | 46 commits on 43 rows; 42 of them neither a claim nor a done | `take`, `beat` and `done` write every time from the clock and `by:` from the session's id; no session types either | the replay compares those fields; metric: correction commits per row, 0 expected |
| the status file's header: `state`, `started`, `heartbeat`, `by`, `outputs`, then `## Resume` and `## Result` | every one of the baseline's 186 rows has the five fields; 185 a Resume, 180 a Result | `take` writes the header and both headings; `done` sets the state and fills the Result | one reader parses all 186 files; mutated |
| a stalled row resumed: claim, read its Resume and its output branch's tip | 18 in the baseline period | `take` prints a stalled row's Resume and its output branch's tip with the claim | the stall resumes replayed as `due.py`'s were |
| a gate log copied into `docs/queue/<ROW>/` | 24 in the baseline period | `gate.sh --brief --log <path>` writes it there (GATE-BRIEF) | the file equals today's log, byte for byte |
| the line doc updated at a row's end (step 7) | 599 commits on all remote branches touch `docs/lines/*.md` | none: the entry is the session's writing; N4 shrinks what it edits | N4's file sizes |
| a draft PR opened | 31 since 12-06, all drafts | none: one API call each | — |
| a reviewed branch merged into the release (gather rows) | 80 merge commits on remote branches | none: conflicts need judgment | — |

The first three go into LEDGER-CMDS (§10); the fourth into GATE-BRIEF. The other three are counted, not commanded.

### N7. A brief gate, measured

`scripts/gate.sh --brief` writes the full log to a file. It prints `GATE OK in N s` and the skipped list, or, on
failure, exactly what it prints today plus the log's path. **Measured:** the 24 gate logs saved 12-10 00:00 to 12-12 23:59 UTC average 15.1 KB (*corrected 12-15*: read "21 since
12-10, 14.1 KB", a bare-date count), about 3 500 tokens of passing output that stays in the conversation for the rest of the row.

* **Result quality:** none: failures read the same.
* **Measure it:** gate output bytes per code row, before and after; from the token records, code rows' peak context.
  Keep it if the difference shows up, drop it if not.

### N8. What loads at a session's start

* **The number:** every token record carries the start load (N1), with no step in the session.
* **The breakdown, once:** in one session on the repository, type `/context` before anything else. It lists the
  system prompt, tools, MCP servers, skills and `CLAUDE.md`, with token counts. Also open the worker task's edit page at
  claude.ai/code and remove connectors it doesn't use. The owner noted skill plugins at about 7 000 tokens a call
  (coordination §Resume 2026-12-12).
* **Result quality:** none, if only unused things go.

## 4. Later: test like code

Each of these changes what a session does, so each runs interleaved against the current instructions:

* Arms alternate by table order among eligible rows of one queue file.
* Outcomes, in order: blockers in the row's review (by a reviewer not told the arm), `-FIX` rows appended, the gate
  passing at the first try, then the token records.
* Each test is pre-registered (`CLAUDE.md` §Measurement).
* Only implementation rows with a tight brief, a gate and mutated tests take part, never reviews, designs, measurement
  protocols or open analysis.
* One change at a time, after this week's baseline.

| change | from | why later |
| --- | --- | --- |
| the builder's self-check before ending | plans-and-starts | changes what the builder does |
| only the next step queued; the finishing session writes the next brief | plans-and-starts | changes who writes briefs, and with what context |
| a background wait for lab-host jobs | plans-and-starts | changes how a session runs; check this week that cloud sessions support it |
| reading habits: `grep` and offsets for files over 20 KB, one step for independent calls | worker-cost | reading less before deciding can miss context |
| lower effort, re-run at high when the gate or review fails | worker-cost | Opus 5.5 on a SWE-bench Pro subset: low 87.4 % at $0.11, medium 92.8 % at $0.21, high 95.3 % at $0.29, low re-run at high 97.0 % at $0.17 (Claude Platform docs, optimizing for cost and intelligence). A benchmark with tests, not these rows |
| Sonnet for bookkeeping | worker-cost | a model change |
| a prompt audit of the worker prompt | worker-cost | Anthropic's audit of support prompts on Opus 5: dropping "verify twice" alone cut cost per ticket by a third; the whole audit cut 14 % and raised accuracy from 92 % to 97 %. Each removed line could matter here |

## 5. Not doing

* **Forced context editing:** measured at 73 % more cost on short runs and 4 % more on long ones.
* **Caveman-style short answers:** these cut output only.
* **The token in a workflow on the work branch.**
* **The rest of plans-and-starts' "considered and left":** kept as it is.

## 6. Order

The weekly allowance resets on Tuesday.

1. **N1:** validate the scripts against a real transcript. The owner merges the settings with the hook. Take the core
   measures' baseline from 12-10 to 12-12, which the ledger already holds.
2. **N8**, and **N3's build checks**: a worker's push starts a workflow; one task runs two sessions; the account's
   concurrent-session limit; the environment refuses the work branch; the fire endpoint.
3. **N3 live.** **N5:** the output cap; the cache pin if the records show `idle>5m` misses.
4. **N6:** `take`, `beat` and `done` first, with their replay; then `host.py`; then `fix` and `changed`; then
   `ghrun.py` if its check passes.
5. **N4,** starting with `client.md`, with its map and review. **N7,** measured.
6. **N2** whenever the owner opens the ultrasound playback line.
7. **Monday:** the week's report, the optional calibration, and next week's order, including which of §4 goes first.

Each change is read against its own metric (N3: empty starts; N4: file sizes; N6: commits and duplicate claims; N7:
gate bytes), not against the week's total, because several land in the same week.

## 7. Open for the owner

* *Added 12-16 (the release coordinator's proposals; not in this design before, which costed sessions, not how rows
  are grouped):* **(a)** one blind session reviews and merges several small PRs in turn, the gate after each merge;
  every check stays and each session's start load (about 38k tokens) and toolchain setup (about 7 of SERVER-LIMITS-REVIEW's
  38 minutes) is paid once. Against it: the context grows per PR and is re-read every later turn, and one PR's reading
  shapes the next. Proposed: merge rows and docs-only reviews batched, code that changes behaviour reviewed alone.
  **(b)** a lab-host check only once the code is final, never after docs-only rows. Neither measured; Monday's records
  can compare a batched session with single ones.

*Added 12-15:* what only the Max account can reach is handed to a session there:
[`docs/queue/usage/max-session.md`](../queue/usage/max-session.md), with the prompt to start it.

* Does work ever run on usage credits? That decides N5's cache pin. *Answered 12-16:* no, the plan only, so no cache
  pin; SETTINGS adds the output cap alone.
* Should finished line-doc entries go to a dated archive, or be left to git?
* Plans-and-starts' owner steps (the token, the environment, merging `start-worker.yml`); merging `.claude/settings.json`
  to the branch sessions start on; creating `claude/usage` or letting the hook create it; setting `USAGE_ACCOUNT=max`
  in the Max account's cloud environment (and in any local Max configuration).
* The row's own plan now and the self-check later, or both now, or both later?
* *Added 12-15:* delete the Pro account's throwaway task "usage-test throwaway (N3 start check)"
  (`trig_01Y42DZTTviwgmwaAic3zcTu`, disabled): auto mode refused this session the delete. Also delete the scratch branch
  `claude/usage-test` (two test records): the session's proxy refuses a branch deletion (HTTP 403), as it refuses
  `refs/claims/*`. A worker on the same proxy could not delete a claim branch either (not checked on Max), so a branch
  claim (§9) would not be released by its owner.
* *Added 12-15:* the allowance series needs a session on the Max account that reads the worker sessions'
  `rate_limit_event`s (N1). The week's report session, or the daily coordination check?

## 8. For the session that builds this

Start from this file and its scripts on `claude/worker-usage`, branched from `claude/work-ledger`. Push only to it
and to scratch branches you delete after. Never touch `claude/work-ledger`, `main` or the release branches.

**Which account.** This session and its test sessions run on the owner's **Pro** account. The weeks' metrics are
the **Max** account's, where the workers run. Everything here must work on either account:

* Test on Pro with `USAGE_ACCOUNT=pro` in your cloud environment's variables, so test records never mix into the
  Max numbers.
* Settings and hooks load from the branch a session starts on. Test them by starting sessions on
  `claude/worker-usage` with a `.claude/settings.json` there, with `USAGE_SCRIPTS_REF=origin/claude/worker-usage`.
  Nothing needs merging to test.
* What needs the Max account (its worker task, the fire endpoint with its token, the concurrent-session limit, the
  real allowance) you can't reach. Test the mechanism with a throwaway task on Pro, then write the owner's steps
  for Max.

In order:

1. **Validate the token record.**
   * In a cloud session of this repository, run `claude -p "Reply with ok" --output-format json`. Compare its `usage`
     with `python3 -I docs/queue/usage.py --json <that session's transcript>`. The tokens must match exactly.
   * Run `usage_hook.py` by hand on your own transcript, with your hook input written to stdin, against a scratch branch
     name (`USAGE_BRANCH=claude/usage-test`). Check the record, then delete the branch.
   * Check that `CLAUDE_CODE_TRANSCRIPT_LOCAL_GC` doesn't trim early entries in a long run.
   * Report the results. If the format doesn't match, fix `usage.py` against the real transcript, with a new fixture
     taken from it (scrubbed), and re-run the mutants.
2. **Measure the baseline** of the core measures from the ledger (appendix B's commands), into the week's report
   skeleton.
3. **Propose the queue rows**, each with a review by another session: SETTINGS (hook, cache, output cap; the owner
   merges), START-WORKER (N3, with its checks), LEDGER-CMDS (N6, `take` / `beat` / `done`), HOST-CMD (N6, `host.py`),
   LINE-DOCS-CLIENT (N4), GATE-BRIEF (N7), WEEK-REPORT (N1). The owner decides what is queued.
4. **Three one-off checks**, each reported in a line:
   * **First of the three, since the allowance series depends on it:** does the repository's `statusLine` run in a
     cloud session? Look for the snapshot file after a turn. Does `USAGE_ACCOUNT`, set in the environment's variables,
     reach the hook?
   * Does GitHub accept a push of `refs/claims/TEST`, and refuse a second create? Delete it after.
   * Can a cloud session read a GitHub Actions run's conclusion (for `ghrun.py`)?
5. **Look for more repeated procedures** the way N6's table was built: commit subjects by kind, status-file sections,
   the procedure's steps, and which files a row touches. Add any with a count and a guard.
6. **Don't start §4 or §9's options 2 and 3.**

## 9. Beyond this week: a message channel instead of commits

**The diagnosis.** Agents coordinate by committing to git and polling it. Since 12-06 that was 186 claims, 190
host-lock commits, 76 host jobs and 99 results through two branches, and 92 appended rows. Since 12-01 it was 1 213
heartbeats. Git is a good record but a poor message bus:

* **Each message costs several steps:** write, commit, rebase, push, and retry when someone else pushed.
* **Races are settled by a failed rebase,** and five rows ran twice anyway.
* **Nothing can wait for an answer** without polling.
* **Every push to the ledger** can start a session.

N6's commands cut the steps per message, but not the medium.

**Waiting and the cache.** A session blocked inside one tool call sends no requests. When it wakes, its next request
reads the cache if the cache is still alive, or rewrites the whole context if not. The main conversation's cache lives
1 hour within the plan, and 5 minutes on usage credits or in subagents. So:

* **An answer expected within about 50 minutes:** wait inside the session, in blocking calls of up to about 9 minutes
  (`host.py run`). Each wake is a cheap read.
* **Longer:** end the session with its Resume, and let the answer start the continuation. A new session pays its start
  load plus what it re-reads. For a large context that should be cheaper than one rewrite. The records give both
  numbers (start load against peak context), so this can be decided by measurement.

**The options, cheapest first:**

1. **Commands over git** (N6, this week).
2. **Git refs as claims and locks.** A claim or a hold is the creation of a ref such as `refs/claims/<ROW>` or
   `refs/holds/host`. Creating a ref that already exists fails, so the claim is atomic. There is no commit, no rebase,
   no history and no branch trigger. A heartbeat moves the ref to a new object carrying the time, and anyone reads them
   all with one `git ls-remote origin 'refs/claims/*'`. Status files are still written at the start and the end, as the
   record. **Check:** GitHub accepts pushes to refs outside `refs/heads` and `refs/tags`.
   *Checked 12-15 (measured):* from a cloud session it can't be tried. `git push` of a commit to `refs/claims/TEST`
   gets HTTP 403, and the REST API's create-ref gets 403 "Write access to this GitHub API path is not permitted through
   this proxy": the session's proxy refuses both, so what GitHub itself does is untested, and the workers, which are
   cloud sessions, can't use such refs. **A branch can serve instead:** pushing a different commit to a branch that
   exists is refused as non-fast-forward with no force (measured on `claude/usage-test`), so a claim made by creating
   `refs/heads/<prefix>/<ROW>`, one commit per claimer, is atomic. Its costs: a workflow that filters on no branch
   runs on each, and the branch list grows. Which prefixes a cloud session may push is not checked; `claude/` works.
3. **A small message service** with atomic claims, holds that expire, a job queue to the lab host, blocking waits, and
   starts on arrival: when a message lands, it calls the fire endpoint.
   * **Where:** not the lab host. It is the thing being measured (two CPUs, one uplink) and must stay unnamed in a public
     repository. Rather a small managed store, its address and token kept in the cloud environment's variables, never in
     a file.
   * **Costs:** a service to build, secure and keep up; its host added to the environment's network allowlist; git no
     longer the only record.

**Recommendation:** option 1 now. Count the coordination steps this week from the records and the commit counts. Open
"the agents' channel" as a line through plans first (N2): its question, options 2 and 3, what rules each out, and how
each is checked. Option 2's check is one push and can run this week (§8).

## 10. Proposed rows (12-15, for the owner; not queued)

In the queue files' format. The owner sets *not before* and *latest*, and decides what is queued and in which file.
*The owner, 12-16:* queue all, in the order WEEK-REPORT, LEDGER-CMDS, GATE-BRIEF, HOST-CMD, LINE-DOCS-CLIENT,
START-WORKER, each with its review. SETTINGS is the output cap only; the hook itself is in (N1).
Each review is blind and by another session. Each brief opens with its own plan (N2): what is decided, the options,
what rules each out, how it is checked.

| row | not before | needs | output | latest |
| --- | --- | --- | --- | --- |
| SETTINGS | | the owner's answer on usage credits (§7) for the cache pin | `.claude/settings.json` on a branch from the one the worker task starts on; one test session's record; its status file; not merged | |
| SETTINGS-REVIEW | | SETTINGS done | findings in its status file; fixes only for a blocker it states | |
| START-WORKER | | the owner's Max check (N3) answered; SETTINGS done | `claude/start-worker` from `main`: `ledger-push.yml`, `start-worker.yml`, the fired task's prompt as text for the owner; checks; its status file; draft PR, not merged | |
| START-WORKER-REVIEW | | START-WORKER done | the same | |
| LEDGER-CMDS | | — | `docs/queue/ledger.py` (`take`, `beat`, `done`) and its tests on `claude/ledger-cmds` from `claude/work-ledger`; the replay; its status file; not merged | |
| LEDGER-CMDS-REVIEW | | LEDGER-CMDS done | the same | |
| HOST-CMD | | LEDGER-CMDS-REVIEW done | `docs/queue/host.py` (`hold`, `free`, `run`) and its tests on `claude/host-cmd` from `claude/work-ledger`; its status file; not merged | |
| HOST-CMD-REVIEW | | HOST-CMD done | the same | |
| LINE-DOCS-CLIENT | | — | `claude/line-docs-client` from `claude/release-v0`: `docs/lines/client.md` in N4's order, finished entries out; the map; its status file; not merged | |
| LINE-DOCS-CLIENT-REVIEW | | LINE-DOCS-CLIENT done | the same | |
| GATE-BRIEF | | — | `claude/gate-brief` from `claude/release-v0`: `scripts/gate.sh --brief`; its status file; not merged | |
| GATE-BRIEF-REVIEW | | GATE-BRIEF done | the same | |
| WEEK-REPORT | | — | `docs/queue/week_report.py` and its test on `claude/week-report` from `claude/worker-usage`; the 12-21 report filled from it; its status file; not merged | |
| WEEK-REPORT-REVIEW | | WEEK-REPORT done | the same | |

### SETTINGS

*Decided:* the record is written by a `Stop` hook, labelled by `USAGE_ACCOUNT`, on `claude/usage` (N1); the output cap
(N5); the cache pin only if the owner says work runs on usage credits. *Options:* the entry of N1 as written, with
`bashOutputMaxChars: 10000` beside it; the status line kept for local sessions, though it does not run in cloud ones.
*Rules out:* any key a cloud session refuses. *Check:* start one session on the branch in the workers' environment
(`USAGE_ACCOUNT=max`): one record on `claude/usage` with `account: "max"`, the author `dary-dc`, the tree untouched;
the record's `requests` against `/cost` or the run's `modelUsage`; a Bash call printing more than 10 000 characters
returns a preview and a path. The owner merges.

### SETTINGS-REVIEW

Blind. The settings read key by key against the settings reference; the check's session re-read from its record; one
mutant: `USAGE_ACCOUNT` unset, which must give `account: ""` and be left out of the allowance.

### START-WORKER

*Decided:* N3 as written, with its two guards. *Measured 12-15 (N3):* the fired text arrives as a second turn, so the
fired task gets its own prompt (no payload: reply `waiting` and end), and the backup timer stays a separate task with
today's prompt. *Options:* as in plans-and-starts §2. *Rules out:* a token reachable from the work branch. *Check:*
`actionlint` on both files; the three conditions of guard 1 and the row-name pattern each mutated and shown to block;
guard 2 read against the start job's script (one POST per row, at most one re-fire, after 10 minutes without a claim);
after the owner merges, one real push to the work branch starts `ledger-push`, and `start-worker` fires one row.

### START-WORKER-REVIEW

Blind. A fork's pull request carrying a workflow named `ledger-push`: shown not to reach `start` (by reading the
conditions, and on a scratch repository if one is available). The fired prompt read against the second-turn finding.

### LEDGER-CMDS

*Decided:* the commands do what the procedure's steps 1 to 5 and 7 and a heartbeat do today, the same writes in one
step (N6), and the three of N6's added table: times and `by:` from the clock and the session, the status file's
header, a stalled row's Resume. *Measured 12-15:* no duplicate claim in the baseline; the gain is steps, not races. *Options:* one script
with subcommands, using `due.py` for the pick. *Rules out:* any write the procedure does not make. *Check:* on a
throwaway origin, a lost race (two `take` of one row) leaves one claim and moves the loser to the next row once; the
replay: at the parent of each of the 522 claim commits since 12-06 00:00 UTC, `take ROW` writes the status file the
real claim wrote, field by field, the time and the session aside; `done` writes one `DONE.log` line, never two. Each conflict check mutated.

### LEDGER-CMDS-REVIEW

Blind. The replay re-run; two mutants of your own on the rebase and retry path.

### HOST-CMD

*Decided:* `hold` and `free` take and free `HOST-LOCK.md` as the procedure does; `run` blocks at most 9 minutes per
call and prints one line (N6, §9 on waits and the cache). *Options:* one script; `run` polls `lab-host/results` with
`git fetch` every 30 s. *Rules out:* anything naming the host. *Check:* a throwaway origin with fake `lab-host/jobs`
and `lab-host/results` branches: a job answered, a job still running at 9 minutes, a stale hold, two holders racing.
Each mutated.

### HOST-CMD-REVIEW

Blind. The tests re-run; the output read for anything that names the host.

### LINE-DOCS-CLIENT

*Decided:* N4's order, §Plan on top, finished entries out. *Measured:* 111 963 bytes at `600b96832`. *Options:* left
to git, or a dated archive (§7, the owner's). *Rules out:* an open item lost. *Check:* the map, one line per removed
entry, "done at <commit or PR>" or "moved to <file>"; the new file's size. The gate's size check covers only the files
already trimmed, since `proposals.md` (142 397), `release.md` and `coordination.md` would fail it today.

### LINE-DOCS-CLIENT-REVIEW

Blind. Every removed entry found in the map and at its commit; every open item, owed run and wait still in the file.

### GATE-BRIEF

*Decided:* N7, with `--log <path>` writing the log where the row keeps it (N6's added table). *Options:* `--brief` prints `GATE OK in N s` and the skipped list on success, today's output plus the
log's path on failure. *Rules out:* a failure that reads differently. *Check:* the gate run with and without `--brief`
on one tip, its output bytes both ways; a failing step forced, both outputs identical up to the path line.

### GATE-BRIEF-REVIEW

Blind. The forced failure re-run; one mutant that drops a line of the failing step's output.

### WEEK-REPORT

*Decided:* the report of N1, with the baseline's commands (`docs/queue/usage/week-2026-12-21.md`). *Measured 12-15:*
the allowance is only in the sessions' `rate_limit_event`s, read with `list_events` by a session on the Max account,
so the script reads them from a file that session writes; it calls no API itself. *Options:* one script over the
ledger, the `claude/usage` records (`account: "max"` only) and that file. *Rules out:* a number without its command.
*Check:* run on the baseline period, it reproduces the baseline column exactly; a record with `account: "pro"` or none
is left out, and named.

### WEEK-REPORT-REVIEW

Blind. The baseline column reproduced; one mutant that keeps a `pro` record.

## Appendix A: the package

| file | what | tested |
| --- | --- | --- |
| `docs/queue/usage.py` | a session's token summary from its transcript: one line, or `--json` | `usage_test.py`: a hand-built transcript and two real ones (`usage_fixture/`) |
| `docs/queue/usage_hook.py` | the `Stop` hook: writes the record, with the latest allowance reading, to `claude/usage` through a private index; retries a rejected push; always exits 0 | `usage_hook_test.py`, a throwaway origin |
| `docs/queue/statusline_usage.py` | the status line: shows the 7-day and 5-hour use, and leaves the snapshot the hook reads | `statusline_usage_test.py`. It does not run in a cloud session (N1) |

`docs/queue/usage_mutants.py` breaks them 17 ways, one at a time in a copy; all 17 fail a test. `usage.py` and the hook
have run on real sessions (N1, 12-15); the status line has not run in a cloud session, and does not (N1).

## Appendix B: how the numbers were measured

*Corrected 12-15:* the commands below that pass a bare date (`--since=2026-12-06`) count from that date at the time of
day they run, so their counts drift by up to a day. The corrected counts in N4, N6 and N7, and the baseline in
[`docs/queue/usage/week-2026-12-21.md`](../queue/usage/week-2026-12-21.md), give every bound a time.

Refs: `claude/work-ledger` `da543e44` (2026-12-14) and `claude/release-v0` as of 2026-12-12.

```bash
git show work-ledger:docs/queue/DONE.log      # distinct rows by suffix: -FIX[-n]-REVIEW, -REVIEW, -FIX[-n], other
git log --since="2026-12-11 00:00 +0000" --until="2026-12-11 23:59:59 +0000" --format=%h work-ledger -- 'docs/queue-*.md' docs/queue/DONE.log | wc -l
git cat-file -s origin/claude/release-v0:docs/lines/client.md
git log --since=2026-12-01 --name-only --format= origin/claude/release-v0 -- 'docs/lines/*.md' | sort | uniq -c
git log --since=2026-12-06 --format=%s work-ledger | sed -E 's/^[A-Z][A-Z0-9-]+:? ?//' | sort | uniq -c | sort -rn   # claim, heartbeat, ...
git log --since=2026-12-06 --format=%s work-ledger | grep -c -i -E "append|-FIX row|appends"
git log --since=2026-12-06 --format=%h work-ledger -- docs/queue/HOST-LOCK.md | wc -l
git rev-list --count --since=2026-12-06 origin/lab-host/jobs; git rev-list --count --since=2026-12-06 origin/lab-host/results
git grep -l -E 'run[s]? [0-9]{11}' work-ledger -- 'docs/queue/*.md' | wc -l
git log --since=2026-12-10 --name-only --format= work-ledger -- 'docs/queue/*gate*'   # then git cat-file -s each
# added 12-15, TZ=UTC, L=da543e44f: N6's added table
git log $L --since="2026-12-06 00:00" --format=%s > subj.txt
grep -c -i -E 'time[s]? as (stamped|pushed)|times? from (the clock|the date command|its commit)|(DONE\.log|claim|Resume)(.s)?( line.s)? time|session token|by token|heartbeat time' subj.txt
git log --remotes --since="2026-12-06 00:00" --format=%H -- 'docs/lines/*.md' | sort -u | wc -l
git log --remotes --since="2026-12-06 00:00" --merges --format=%H | sort -u | wc -l
gh api -X GET search/issues -f q='repo:dary-dc/wt-pacs is:pr is:draft created:2026-12-06..2026-12-14' --jq .total_count
```

Sources, read 2026-12-14 and 2026-12-15:
* Claude Code docs: scheduled tasks (API trigger, usage and limits), prompt caching, settings (settings in cloud
  sessions), cloud environments (which hooks run in cloud sessions), settings reference (`promptCacheTtl`,
  `bashOutputMaxChars`), tools reference (output limits), sessions (transcripts), monitoring usage.
* Claude Platform docs: routines fire, pricing, optimizing for cost and intelligence.
* GitHub docs: events that trigger workflows (`workflow_run`).
* Community reports on plan accounting (unofficial).
