state: done
started: 2026-12-16 13:16 UTC
heartbeat: 2026-12-16 13:17 UTC
by: TrnAPhX5
outputs: claude/row-plans 0faca9e11, PR 548

## Resume

2026-12-16 13:16 UTC: fade8035f on claude/row-plans: procedure step 6, the fix-loop rule and the schema carry the row plan. Next: the example (WORKER-PROMPT-FIX's brief with its plan) in this status file, then the PR and done.
2026-12-16 13:16 UTC: claimed. Next: the brief.

## Example: a past fix-loop brief with its plan

WORKER-PROMPT-FIX's brief (`docs/queue-usage-2026-12-16.md`, appended by WORKER-PROMPT-REVIEW) as step 6 now asks a
writer to open it. The plan is this row's rewrite of the brief's own content, not what that row's session wrote.

> ### WORKER-PROMPT-FIX (appended by WORKER-PROMPT-REVIEW, 12-16: blocker B1; m1)
>
> *Decided:* B1 of `docs/queue/WORKER-PROMPT-REVIEW/findings.md` is closed: a waiting row's hold on the lab host never
> passes `host.py`'s `STALE_SECONDS` between two waits. m1 (the gate log needs a ledger checkout no command provides)
> only if cheap. *Options, simplest first:* (1) the prompt's wait shortened to `STALE_SECONDS - BEAT_SECONDS` less a
> turn's margin; (2) `host.py`'s `wait_for` beats the hold while it waits. *Rules out:* (1) when a worker's turn
> between two waits can outlast the margin, which the prompt cannot bound; anything else in the procedure or prompt.
> *Check:* a test that fails on 3418e7b2d and passes on the fix, mutated (the beat removed); m1's steps run on a
> throwaway origin. **Review:** WORKER-PROMPT-FIX-REVIEW.

## Result

Done: option (1) of the brief. `docs/queue-2026-11-24.md` step 6 "Plan first": a brief opens with the row's plan (N2:
decided, options simplest first, what rules each out, how it is checked); when it has none the worker writes it as
`## Plan` in its status file before other work; a resume reads it, a review reads the work against it. Brief writers
(the coordinator, a review's fix loop) open each brief with it; the schema gains the optional `## Plan`. Nothing else
changed; steps not renumbered. Check (derived, by running the functions): `ledger.py` fields, state, beat and done keep
a `## Plan` section intact. Example: WORKER-PROMPT-FIX's brief rewritten with its plan, in this file. No reason in the
procedure's text against option (1) was found. Docs only; the gate was not run. No fixtures involved.
Outputs: `claude/row-plans` 0faca9e11, draft PR 548 into `claude/work-ledger`, not merged; ROW-PLANS-REVIEW next.
For the owner: from now on each row starts from a short plan, written by whoever writes its brief, or by the worker
itself when the brief lacks one, so its reviewer checks the work against what was meant before checking the details.
