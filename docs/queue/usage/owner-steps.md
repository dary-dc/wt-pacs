# The worker-usage steps done in a browser

What only the owner's accounts can do for the worker-usage work (`max-session.md` §Pending, steps 4, 5 and 8), written
so a browser session can do them with the owner watching. The coordinator does the rest after: it puts
`ledger-push.yml` on this branch, checks the new task with its tools, and runs the live check.

**Never handle the token.** Step A1 generates a token, which the browser session never reads, copies or types. The
owner copies it into the GitHub secret in step A2.

## A. A task started by GitHub Actions (N3, `docs/worker-start.md` on `main`)

Today worker D starts on every push to the ledger and on its 04:15 timer, even when no row is ready. With this, a
workflow on `main` checks which rows are ready, then fires one session per ready row.

**A1. The task (Max account).** At https://claude.ai/code/routines, open "wt-pacs queue worker (Opus) D" and note its
repository, environment, model, tools and connectors. Then create a new task:

* name: `wt-pacs queue worker (fired)`;
* repository, environment, model, allowed tools and connectors: the same as D's, nothing more (connectors the page adds
  by itself and D does not have are removed);
* no schedule; a fresh session per fire;
* prompt: the whole of [`fired-prompt.txt`](fired-prompt.txt) on `claude/work-ledger`, pasted as it is;
* an API trigger. The owner generates its token and keeps it for A2.

Report the new task's id (`trig_…`, in its page's address).

**A2. The environment (GitHub).** At https://github.com/dary-dc/wt-pacs/settings/environments create `worker-start`:

* deployment branches and tags: selected, one rule, `main`;
* environment variable `ROUTINE_ID`: the task id from A1;
* environment secret `ROUTINE_TOKEN`: open the form; **the owner pastes the token** and saves.

## B. What loads at a session's start (N8, `docs/design/worker-usage.md` on `claude/worker-usage`)

At https://claude.ai/code start a new session on `dary-dc/wt-pacs` in D's environment, and send `/context` as its
first and only message. Copy the whole answer (every category with its token count) into the report, then archive the
session. Change no connector: the coordinator decides which go, from this answer.

## C. Clean-up

Each item is named; delete nothing else.

* Pro account, https://claude.ai/code/routines: the disabled task "usage-test throwaway (N3 start check)". If the
  browser is signed in to the Max account only, skip it and say so.
* Max account, same page: the disabled task "start check (throwaway)" and the six disabled tasks named
  "wt-pacs <ROW> (one-off, 12-16)". A task that is enabled, or whose name differs, is left and reported.
* https://github.com/dary-dc/wt-pacs/branches: the branch `claude/usage-test` (two commits, each a usage record).

## The report

A plain list: A1's task id and its settings as saved; A2 done or not (the secret by the owner); B's `/context` answer
in full; C, each item deleted, skipped or left, with why.
