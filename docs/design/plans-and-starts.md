# Plans first, and worker sessions started only when a row is ready

A proposal (2026-12-14), for the owner's review. Nothing in the workers, their prompt, the procedure or the workflows is
changed by it yet. It continues [`queue-lean.md`](queue-lean.md) (its option 4 weighed event-started workers; the owner chose them on 2026-12-10).

## What the work costs now

From `docs/queue/DONE.log`, 2026-12-06 to 12-13, and the reviews' status files:

* **186 rows finished**: 60 rows of work (build, measure, theory), 60 reviews of them, 33 fixes, 33 reviews of fixes.
  Two sessions in three check or fix.
* **About 45 blockers in the 41 reviews that led to a fix.** One reading of each blocker's line, by one reader:

  | the blocker | about | examples |
  | --- | --- | --- |
  | contradicts something already written: a retired design, the owner's answer, an amendment, the release's default, a doc's setting | 14 | BBR-COST, IMAGES-DEV-PROD, VIEW-DK-BUILD, LINK-CEILING |
  | the measurement cannot answer its question | 7 | H2-ARM-DESIGN, H3-ARMS-DESIGN, US-ELEMENT-BENCH |
  | the conclusion goes past its own rows | 16 | FILL-GAP-SPLIT, TCP-WAYS-RUN, MODES-ONE-WINDOW |
  | a bug in code or configuration | 8 | KEEP-WHAT-ARRIVES, DECODE-FAIL-RANKED |

  The first two groups, about 21, are what a plan written before the work catches. Each one caught early saves a fix
  and its review.
* **A direction built before the simpler one was weighed**: the ultrasound playback line took 20 sessions since 12-06
  (IMAGES-DEV-PROD, ELEMENT-LAYOUT-BUILD, US-MP4-H3-BUILD, US-ELEMENT-BENCH, with their reviews and fixes) before
  the plain `<video src=URL>` was set against feeding fragments to the element.
* **Theory loops too**: EXACT-BEHIND-FILL, a page of reasoning only, took 8 sessions, its first blocker a misreading of
  how the server ends a stream that `docs/WIRE.md` states.
* **Empty starts**: every push to `claude/work-ledger` that changes a queue file or `DONE.log` starts an Opus session,
  which runs `due.py` and often ends with "nothing due". 12-11 had about 110 such commits against 91 rows done. How many
  ended empty is not counted (it needs the run history); each pays a session's start (an estimate: 25 to 30 thousand
  tokens of prompt and instructions, about 1 to 5 % of a working session).

## This week

Two changes that add checks or remove empty sessions; neither removes a review, a fix round or a model.

### 1. Plans first

**A line opens with a plan, worked out in the owner's design session.** The owner runs one interactive session per
topic: it drafts the plan with the owner, starts quick checks directly (no queue row; the result comes back to the
session), and the owner learns the subject on the way. The plan is written to the line's doc, `docs/lines/<line>.md`
§Plan, with five items:

1. **The question**, and what answer would change what we do.
2. **What is already decided or measured** on the subject: the owner's settled points, retired designs, the release's
   defaults, earlier rows. Pointers, and sources quoted verbatim.
3. **The options, simplest first.** A reference point is marked as one (static nginx over HTTP/3 is a reference, not a
   candidate).
4. **What would rule each option out**, from the settled points (send-once, lossless, mobile on a lossy link, no server
   caps) and the subject's own (browser cache control, the server's cost of streaming).
5. **How it is checked**: the arms, with the control arm (the release as it is, or the reference); interleaved, with n;
   the decision rule, written before the run; the fixtures and their limits; where the host saturates.

A blind review row checks the plan. The owner then opens the line (`opened <date>` under §Plan) and rows are queued
from it. **No row is queued for a line that is not open.**

**Each row's brief opens with its own short plan**: items 2 to 5 for that row, three lines for a small build, pointing to
the line's §Plan. The worker reads item 2's pointers before starting and checks its result against them before ending.
A contradiction it cannot resolve ends the row `blocked` for the owner, instead of building past it.

**What the owner does**: runs the design session for each line; reads the plan's review; opens the line; decides where a
row stops. Lines wait on the owner, so less runs on a school day: that is the trade, chosen for understanding.

**The first line: ultrasound playback.** Item 2 starts from what US-MP4-H3-BUILD, ELEMENT-LAYOUT-BUILD and
US-ELEMENT-BENCH built and measured; item 3 sets the plain `<video src=URL>` before feeding fragments to the element,
with static nginx over HTTP/3 as the reference; item 4 includes send-once, which either option may fail.

**How it is measured**: per line, the sessions spent, the options dropped at the plan stage before anything ran, and the
fix rounds per row; per review, its blockers in the four groups above. Before: 12-06 to 12-13. This is a before and after,
not interleaved (the owner's part cannot be split), so it is labelled **not measured**. For a cleaner read of the row's
own plan, alternate rows can run with and without it for two weeks; not proposed by default, since it withholds the plan
from half the rows.

### 2. Worker sessions started on GitHub, only when a row is ready

Two GitHub Actions workflows. The first notices the push; the second, on `main`, decides and starts.

* **`.github/workflows/ledger-push.yml` on `claude/work-ledger`**: runs on a push to that branch changing
  `docs/queue-*.md` or `docs/queue/DONE.log`. One step that does nothing; no permissions, no secrets. GitHub reads a
  push's workflow from the pushed branch, so this file has to live there; any session can edit it, and at worst stops
  starts (the backup timer then takes the row).
* **`.github/workflows/start-worker.yml` on `main`**: runs when `ledger-push` completes on `claude/work-ledger`
  (`workflow_run`). GitHub: "This event will only trigger a workflow run if the workflow file exists on the default
  branch", and it is "able to access secrets and write tokens, even if the previous workflow was not." Runs never overlap
  (one `concurrency` group). Two jobs:
  * **`ready`**, no secrets, read-only: fetches `claude/work-ledger` and runs its `due.py`, for the rows a worker can take
    and the count of rows running. `due.py` stays on the work branch; it runs where the token is not.
  * **`start`**, in the environment `worker-start`: accepts only names of the form `[A-Z][A-Z0-9-]+` that `ready`
    listed; starts at most **2 worker sessions running at once** (2 less the rows running); starts each through the
    queue worker's API trigger with the row's name as the fire text; then waits, up to 10 minutes, until that row's
    claim is on the work branch, so the next run never starts it twice. Rows marked (Fable) are left to the backup
    timer until a queue worker (Fable) exists.
* **The token** lives in the environment `worker-start`, its deployment branches set to `main`. GitHub: "Secrets stored
  in an environment are only available to workflow jobs that reference the environment", and "The deployment branch or
  tag rule is matched against the `GITHUB_REF` of the workflow run"; a `workflow_run` run's `GITHUB_REF` is the default
  branch. A workflow on the work branch that names the environment is refused.
* **The queue worker's prompt**: when a `<routine-fire-payload>` block names a row, take that row only, once `due.py`
  lists it; otherwise run the procedure as today (the backup timer's start).
* **Kept**: the 04:15 backup timer. **Removed**, once the checks below pass: the queue worker's GitHub push trigger.

**Not verified, checked first in the build**: that a push by a worker session starts an Actions workflow (no workflow
runs on the work branch today); that one scheduled task runs two sessions at once; that the environment refuses a job
from the work branch; the fire endpoint, in research preview under the beta header `experimental-cc-routine-2026-04-01`.
Its limits: 30 starts an hour per scheduled task, 100 an hour per account.

**Cost**: a row starts about 30 to 60 s after its push (an estimate) instead of about 5 s.

**What the owner does, once**:

1. On <https://claude.ai/code/routines>, open the queue worker, add an API trigger, generate its token, copy it.
2. On GitHub, Settings, Environments: create `worker-start`, deployment branches `main` only, and add the token as a
   secret.
3. Merge `start-worker.yml` into `main`.
4. After the checks pass: remove the queue worker's GitHub trigger, pause E, rename D.

**How it is measured**: worker sessions ending "nothing due" per day, from the run history, the week before and the week
after. It counts an event the change removes, so it needs no control arm.

### Names

* **queue worker (Opus)**: the scheduled task that takes one queue row; today "wt-pacs queue worker (Opus) D"
  (`trig_01CpA9SUS9qTvrEeUHL845RT`). Renaming keeps its id. A **queue worker (Fable)** would be its partner for Fable
  rows: the model is set in the task.
* **worker session**: one run it starts. One task runs several at once, so a second Opus task adds nothing; E
  (`trig_01R63jZZatN64Lxyqb75JRi2`) is paused at step 4, and deleted once D is seen running two at once.

## Next week

Each changes what a session does, so each is measured interleaved against the current instructions:

* **The builder's self-check** against the reviewer's checklist before ending (each test mutated, each number
  reproduced, each source quoted).
* **Only the next step queued**: the session finishing a step writes the next row's brief; the coordinator no longer
  writes briefs ahead.
* **A background wait for jobs on the lab host**: a command polls the results branch while the model does nothing, and
  the session goes on when the result lands. Whether cloud sessions support it is checked first.

## Considered and left

* **Dropping E's timer and the daily coordination check**: insurance at most one session a day.
* **The ready-row check on the lab host**: the work system must not depend on the lab's machine.
* **One workflow on the work branch holding the token**: any session could read it.
* **A five-minute timer on `main`**: simplest and safe, but up to five minutes before each step.
