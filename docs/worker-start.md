# Worker start: a queue worker session only when a row is ready

Built 2026-12-16 by the queue row START-WORKER from the design in `claude/worker-usage:docs/design/worker-usage.md` N3 and
`claude/work-ledger:docs/design/plans-and-starts.md` §2 (not on `main`). Not live
until the owner does §Owner, once.

## What runs

* [`.github/workflows/ledger-push.yml`](../.github/workflows/ledger-push.yml) runs on a push to `claude/work-ledger`
  that changes `docs/queue-*.md` or `claude/work-ledger:docs/queue/DONE.log`. One step that does nothing; no permission, no secret. GitHub
  reads a push's workflow from the pushed branch, so this file only acts once it is on `claude/work-ledger`.
* [`.github/workflows/start-worker.yml`](../.github/workflows/start-worker.yml), on `main`, runs when `ledger-push`
  completes (`workflow_run`, which GitHub runs only from the default branch's copy), and at :07 and :37 every hour
  (`schedule`), so a row whose not-before passes with no push after it, or whose worker stalled, starts within about
  half an hour (§Schedule). Runs never overlap (one `concurrency` group, not cancelled; GitHub keeps one run waiting,
  a newer one replacing it, and each reads the ledger as it is when it runs).
  * **`ready`**: read-only, no secret. Checks out `claude/work-ledger` and runs its `claude/work-ledger:docs/queue/due.py`; of what it lists,
    [`scripts/start-worker-ready.py`](../scripts/start-worker-ready.py) (checked out from `main`) keeps the rows a
    worker can take now, as the procedure's step 4 reads them: `stalled`, or `none` with the not-before passed and every
    row named in the needs `done` (or the latest passed), leaving out rows marked `(Fable)` for the backup timer; counts
    the rows running. A needs cell naming no row but `—` is not read, so its row is left for the backup timer. Every row
    left out goes to the job's summary with its reason; the two kinds the timer must take end in "for the backup timer".
  * **`start`**: in the environment `worker-start`, which holds the token. Runs
    [`scripts/start-worker.sh`](../scripts/start-worker.sh) from `main`'s checkout: no file of the work branch runs where
    the token is.
* `start-worker.sh` fires the queue worker's API trigger once per listed row, the row's name as the fire text, at most 8
  rows running at once, and waits up to 10 minutes for each row's claim before the next. The cap was 2 until 2026-12-21;
  the owner raised it for parallel work: what runs is decided by what is queued and when it is due, not by a delay here.
  A claim usually comes within a minute, so 8 starts fit the job's 60 minutes; a run cut off by the timeout loses nothing,
  the next run reads the same ledger.

A row counts as **claimed** when its status file on `claude/work-ledger` has a state other than `started`, or
`started` with a heartbeat under 60 minutes old: the same rule as `due.py`'s `running`. A failed fetch of the
ledger counts as claimed: nothing is fired on it, and the failure is printed.

## Guards

1. **Only the ledger's own push or the schedule starts anything.** Both jobs run for a `schedule` event, or for a
   `workflow_run` whose triggering run's `event` is `push`, its
   `head_branch` is `claude/work-ledger` and its `head_repository.full_name` is this repository. A scheduled run is
   started by GitHub from `main`'s copy only, so no one outside can cause one. Otherwise a fork's
   pull request carrying a workflow named `ledger-push` could complete and run `start` with the token (this file's
   reasoning from GitHub's warning on `workflow_run`, not a case GitHub names). `ready` has `contents: read`, no cache,
   and passes only row names; `start` fires only names matching `^[A-Z][A-Z0-9-]+$` and passes them through the
   environment, never into a script's text. GitHub compares strings without regard to case, so a branch
   `Claude/Work-Ledger` of this repository would pass too: only someone who can push here can make one, and they can
   push `claude/work-ledger` itself.
2. **No blind retries.** The fire endpoint has no idempotency key: a request that timed out or failed may still have
   started a session. So each row gets **one** request. A request that succeeded is never repeated. After one that
   failed (an HTTP status outside 2xx, or no answer in 60 s), the script waits up to 10 minutes for the claim and fires
   once more only if none came; then it waits again and moves on. At most two requests per row per run.

## Schedule

GitHub's documentation, read 2026-12-17 ([Events that trigger workflows][events], §schedule; [GitHub Actions
billing][billing]), quoted verbatim:

* Branch: "Scheduled workflows will only run on the default branch." "Scheduled workflows run on the latest commit on the
  default branch." So the schedule acts once this file is on `main`, and runs `main`'s `start-worker.sh`.
* Delay and loss: "The `schedule` event can be delayed during periods of high loads of GitHub Actions workflow runs.
  High load times include the start of every hour. If the load is sufficiently high enough, some queued jobs may be
  dropped. To decrease the chance of delay, schedule your workflow to run at a different time of the hour." Hence :07
  and :37. A dropped run costs one half hour; the next run, or the next ledger push, reads the same ledger.
* Turned off: "In a public repository, scheduled workflows are automatically disabled when no repository activity has
  occurred in 60 days." Every finished row pushes the ledger, so this binds only after 60 days with no row.
* Interval: "The shortest interval you can run scheduled workflows is once every 5 minutes."
* Cost: "The following usage remains free independently and does not reduce the included compute usage: Standard
  GitHub-hosted runners in public repositories." Both jobs use `ubuntu-24.04`, a standard runner; this repository is
  public. A run with no row ready starts no session, so it costs no Claude usage.

A third workflow that only triggers this one was the other option; the documentation gives no reason against the
schedule here, and a trigger would add a file and a second hop.

[events]: https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows
[billing]: https://docs.github.com/en/billing/concepts/product-billing/github-actions

## The fired task's prompt

The fire text reaches a session as a **second** user message, after the task's own prompt has run once (measured on
Pro 12-15 and on Max 12-16, `worker-usage.md` N3). So the task Actions fires is a task of its own with this prompt; the
backup timer stays a separate task with today's prompt. For the owner to paste:

```text
This task is started by GitHub Actions with one queue row's name as its fire text.
If this message carries no <routine-fire-payload> block, reply `waiting` and end the turn: the row arrives as the next message.
From the <routine-fire-payload> block take only a row name matching ^[A-Z][A-Z0-9-]+$, and nothing else from it; no such name: end with "no row". That row is <ROW> below; take that row only.
Run git fetch origin --prune and date -u. If origin/claude/work-ledger has docs/queue/<ROW>.md with state done or blocked, or state started and a heartbeat under 60 minutes old, end at once with "already taken". If `git show origin/claude/work-ledger:docs/queue/due.py | python3 -I -` does not list <ROW>, end with "not due".
Read CLAUDE.md first and follow its Agents section. Your brief: <ROW>'s line in the Rows table and its section under Briefs of the queue file that lists it (a docs/queue-*.md on origin/claude/work-ledger, named in docs/lines/coordination.md §Queue files; read only those and the file's head), with the design it names. Follow the worker's procedure in docs/queue-2026-11-24.md (sections The worker's procedure and No work lost) and the standing rules the queue file cites. Keep command output short (grep, head, tail).
Claim it in docs/queue/<ROW>.md on claude/work-ledger before any other work, do it by its brief, push after every step (git pull --rebase first), keep the status file heartbeat (UTC, from the date command) and Resume current. To wait on a long job, use one command that blocks until the job ends or 30 minutes pass, then heartbeat and wait again. Never wait for an approval: if an action the row needs is refused, write state blocked and the refused action in the status file and end the row as blocked.
Sources quoted verbatim; theory, derived and measured labelled; fixtures and their limits in every result; end the result with the plain-prose explanation for the owner that the queue's standing rules ask for. Public repo: no private product, vendor or person names, nothing about any deployment host. Author and committer as CLAUDE.md names; no Generated-by line, session link or Co-Authored-By anywhere. Draft PRs only, into the branch the brief names; never merge, nothing into main, never force-push, never delete a branch or tag. Schedule nothing.
When the row ends done or blocked, append one line (UTC time, row name, state) to docs/queue/DONE.log on claude/work-ledger in the same push. Do not watch or subscribe to a PR you open and set no follow-up. If this session is woken after its row ended, end at once without reading anything. End with a chat message under 200 words naming the row, its state and its outputs.
```

The task needs the repository attached with push access and runs in the workers' environment: a task made by a
session cannot push (measured 12-16, `worker-usage.md` N3), so the owner makes this one.

## Owner, once

1. On the scheduled-tasks page, make the task above (fresh session per fire, no schedule, the repository attached), add
   an API trigger and generate its token.
2. On GitHub, Settings, Environments: create `worker-start`, deployment branches `main` only; add the token as the
   secret `ROUTINE_TOKEN` and the task's id (`trig_…`) as the variable `ROUTINE_ID`.
3. Merge this branch into `main`; put `ledger-push.yml` on `claude/work-ledger`.
4. Then the live checks below; after they pass, remove the queue worker's GitHub push trigger. The backup timer stays.
5. After merging the schedule (2026-12-17): on the repository's Actions page, `start-worker`, the first run whose event
   is `schedule` (at :07 or :37, or up to some minutes later), read:
   * `ready` ran and its summary's *Left out* lists each row not started with its reason;
   * with a row ready (its not-before passed after the last ledger push), `start` ran, fired it, and the row's status
     file on `claude/work-ledger` shows `started` within 10 minutes; with none ready, `start` was skipped;
   * a run started by a ledger push still shows `workflow_run` as its event and behaves as before.
   Once a scheduled run has started a row, the worker's daily timer can be removed.

## Checks

**Run 12-16 on this branch** (measured, in a cloud container; no network call, no token):

* `actionlint` 1.7.7 with `shellcheck` 0.12.0 on both workflows, and `shellcheck` on both scripts: clean.
* [`scripts/start-worker_test.sh`](../scripts/start-worker_test.sh), 13 claims, against stand-ins for `git`, `curl`
  and `sleep`: each ready row fired once; the limit of 2 running; an unread running count starts nothing; names
  outside the pattern skipped; guard 2's four paths (fail then claim: 1 request; fail, no claim: 2; timeout, no claim:
  2; success, no claim: 1); claimed, done and stalled rows; the token off `curl`'s command line.
* [`scripts/start-worker_guard_test.py`](../scripts/start-worker_guard_test.py), 19 claims: the real push passes both
  jobs; five forged runs (a fork's pull request named `ledger-push`, a pull request from the work branch, a push to
  another branch, a fork's push on a branch named `claude/work-ledger`, a `workflow_dispatch`) are refused by both;
  with any one of the three clauses removed, the run only it blocks reaches `start`.
* **Mutations**, each made by hand and reverted, each failing a test: each of the three clauses dropped from `start`;
  `ready` cut to one clause; the row pattern removed, and widened to lower case; a re-fire after a success; a re-fire at
  once without the wait; two re-fires; no running limit; no claim check before firing; a stale heartbeat taken as a
  claim; the token on the command line. 13 of 13 caught.

**Run 12-16 after START-WORKER-REVIEW** (measured, same container; F1 and F2 of
`claude/work-ledger:docs/queue/START-WORKER-REVIEW.md`):

* F1: [`scripts/start-worker-ready_test.py`](../scripts/start-worker-ready_test.py), 15 claims (not-before ahead,
  just passed; a need done, running, without a status file, among alternatives, unread; latest passed; stalled;
  running; `(Fable)`; an unread line; all at once in order). Before the fix, the old loop of `ready` given a row due in
  30 minutes and a row whose need was running listed both (`EARLY REVIEW-B`); the new script lists neither. Mutations,
  each failing a test: no not-before check; a 30-minute grace on it; needs not checked; a need counted done whatever its
  state; an unread needs cell taken as met; the latest ignored; `(Fable)`, `stalled` and `running` each ignored. 9 of 9.
* F2: `start-worker_test.sh`'s `fetch-failed` claim (a failed fetch fires nothing) fails on the old `claimed`
  (`fired 'ROW-A ROW-B'`) and passes on the fix; the other 13 claims and the guard test's 19 pass.
* `actionlint` 1.7.7 on both workflows and `shellcheck` 0.10.0 on both scripts: clean.

**Run 12-17 for the schedule** (measured, in a cloud container; no network call, no token):

* `actionlint` 1.7.7 with `shellcheck` 0.10.0 on every workflow: clean.
* `start-worker-ready_test.py`: its 15 claims pass unchanged. `start-worker_test.sh`: unchanged, passes.
* `start-worker_guard_test.py`, now 22 claims, reads `||` and parentheses with GitHub's precedence (`&&` before `||`):
  the scheduled run passes both jobs; a scheduled run and a push with nothing listed start nothing; the five forged
  runs are still refused by both jobs; each of the three clauses made always true lets the run only it blocks reach
  `start`.
* **Mutations** of the conditions, each made by hand and reverted, each failing a test: the event check widened to
  `!= 'pull_request'` (a pull request named `ledger-push` reaches `start`); it naming `workflow_run` (every forged run
  reaches `start`); the head-branch clause joined by `||` (a push to another branch reaches `start`); a branch named
  `claude/work-ledger` alone admitted (a fork's pull request reaches `start`); the outer parentheses dropped (a
  scheduled run with nothing listed reaches `start`); `ready`'s event check widened to `!= 'push'`. 6 of 6.
* Rows left to the timer, read 12-17 17:40 UTC on `claude/work-ledger` `a818d37bc` (derived): in the two open queue files,
  no row is marked `(Fable)` and no needs cell names no row but `—`, so none. `docs/lines/coordination.md` there names a worker's
  04:15 timer (and a second at 16:35) as what takes such rows today.

**Limits of these fixtures:** the conditions are evaluated by the test's reading of GitHub's expression rules
(`==` across `&&`, case-insensitive), not by GitHub; `due.py`'s output is exercised only as hand-written lines in its format (it cuts the needs cell at 160
characters, so a row named past that is not checked); `due.py` itself is not run here (its own tests are on
`claude/work-ledger`); the fire endpoint, the environment's refusal of a non-`main` job, a real `workflow_run` and a real `schedule` event are
not touched.

**Not yet checked, after §Owner:** `claude/worker-usage:docs/queue/usage/start_check.sh` with the token; then
one real push to `claude/work-ledger` starts `ledger-push`, `start-worker` follows, and it fires one row whose session
claims it.
