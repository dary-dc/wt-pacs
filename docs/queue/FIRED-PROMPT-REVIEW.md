state: done
started: 2026-12-16 13:18 UTC
heartbeat: 2026-12-16 13:19 UTC
by: SprDcFfY
outputs: none (review only, no blocker); findings in this file

## Resume

2026-12-16 13:19 UTC: read all three texts (fired-prompt.txt e924d444e, worker-prompt.txt, main's docs/worker-start.md); no blocker; next: coordination line, then ledger.py done
2026-12-16 13:18 UTC: claimed. Next: the brief.

## Result

* No blocker; nothing fixed, no branch, no PR. Read blind, word by word: `docs/queue/usage/fired-prompt.txt` (e924d444e) against
  `docs/worker-start.md`'s prompt on `main` and `docs/queue/usage/worker-prompt.txt`.
* Measured: guards (payload, row name pattern, already taken, not due) and the brief line byte-identical to the source; claim,
  heartbeat, wait, finish as D's with `<ROW>`; "never merge" replaced by D's merge rule verbatim. Non-ASCII: the source's `§` only.
* m1: dropped from D's: "never poll more often or start a second waiter on the same job"; also two notes ("that push starts
  the next worker", "its review row reads it"), harmless.
* M1 (added beyond the two decided kinds, shared with D's prompt): "through mcp__github__create_pull_request". Measured in this
  session 12-16 13:2x UTC: no such tool is offered (ToolSearch finds none; the session says GitHub's built-in tools are retired,
  PRs through `gh api` REST). Not a blocker here, as it matches the reviewed prompt; fix both prompts together.
* m2 (pre-existing): the procedure's step 1, cited by both prompts, still ends "queue closed" after 2026-11-27.
* Fixtures and limits: three texts read; no fired session, Actions run or fire endpoint exercised; M1 is one session's tool list.
In plain words: the fired task's prompt changes only what it should: the ledger commands and the review-row merge rule, so
it is safe to apply. One clause both prompts share names a PR tool these sessions no longer have; change both at once
(for example "open draft PRs with gh api") rather than this one alone.
