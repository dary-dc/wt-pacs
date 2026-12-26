state: started
started: 2026-12-26 02:57 UTC
heartbeat: 2026-12-26 03:03 UTC
by: DiXwutBA
outputs: docs/queue/CONTROLLER-DECISION/page.md on claude/work-ledger 171d16078

## Plan

Decides: what the release starts with in place of quinn's `bbr` (first line, from the evidence on file), and what the product after should use; the fewest tests that settle what theory leaves.
Options, simplest first: `cubic-restart` (quinn's Cubic + our restart), plain Cubic, NewReno, `bbr-bound`, quinn BBR + PRs 3101/3102, quinn PR 2481 BBRv3 (main only), noq BBRv3, a stack change.
Ruled out by: the owner's word (quinn's BBR as it is: no candidate); quinn 0.11 vs `main` (PR 2481 needs `main`); measured cost on file (policer bytes, 1 % loss fill, the far-jump queue).
Frame: LINKS-AND-NEEDS' N1-N7 against each link kind, each cell labelled theory / measured / sourced.
Also: `docs/transport/controllers.md` gains the 12-09 PR 2481 shaped-lab run and draft-07's application-limited words, on `claude/controller-decision` from `claude/controllers-by-spec`, draft PR into it.
Checked by: every figure pointed to its page; each quote re-read at source; the tests each with a refuting prediction.

## Resume

2026-12-26 03:03 UTC: 03:45 page.md pushed (ledger 171d16078). Next: controllers.md §Measured beside the specifications on claude/controller-decision from claude/controllers-by-spec, draft PR into it; line doc; done
2026-12-26 03:00 UTC: 03:20 plan pushed; sources read (four pages, PR 2481 12-09 comment and its gist via fetch, draft-07 app-limited). Next: reviews' findings, sqs.md §5-6, then page.md and controllers.md
2026-12-26 02:57 UTC: claimed. Next: the brief.

## Result
