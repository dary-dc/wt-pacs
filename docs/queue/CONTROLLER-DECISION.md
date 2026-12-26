state: done
started: 2026-12-26 02:57 UTC
heartbeat: 2026-12-26 03:05 UTC
by: DiXwutBA
outputs: docs/queue/CONTROLLER-DECISION/page.md on claude/work-ledger 4b061a6d6; claude/controller-decision a00a8d076, PR 955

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

Done 2026-12-26. First line: the release should start with `cubic-restart` (Cubic restarted after a silence, 12 000 B first window) in place of `bbr`, from the evidence on file, before any test; `bbr` lab and demo only, `bbr-bound` no candidate. The change waits for the owner.
Page: `docs/queue/CONTROLLER-DECISION/page.md` (ledger). It holds each option against N1–N7 on each link kind, labelled theory, derived or measured.
The new source is one shaped-lab run on quinn PR 2481 (12-09, a user's, a shared host, iid loss, bulk upload). At 100 Mbit/s, 50 ms and 1 % loss: the old BBR 98.9 Mbit/s with 25.5 % of its packets lost at the queue, BBRv3 19.0, Cubic 2.9 (the Mathis rate 2.83, D). Behind a policer 50.6 · 17.0 · 0.23 % lost.
Draft-07: the loss cut is armed only when the flow is not app-limited.
Product after: the lab candidate is Cubic that skips the cut on a loss met by no queue, under a 2 % bound a round (`cubic-classify` + the bound). BBRv3 waits for a pacer that reads its rate (quinn `main` or a move).
Tests K1–K4, each with a refuting prediction, no phone, on LINKS-FROM-RECORDINGS' links.
Sitting C restated: `cubic-restart` against the candidate once K3 holds; `bbr` and `bbr-bound` withdrawn; else `cubic-restart` alone for the three facts.
`controllers.md` gains the run and draft-07's app-limited words: `claude/controller-decision` `a00a8d076`, draft PR 955 into `claude/controllers-by-spec`.
Limits: the run was read through a page fetch (API refused), so the review re-reads it at source. The gate stops at its WASM prerequisite here, and CI did not run.
For the owner: quinn's BBR remembers its fastest burst forever, which makes jumps wait and wastes bytes. Cubic was faster on your Wi-Fi and wastes almost nothing. Its cost is a slower load where random loss is high (16 s instead of 2.7 at one packet in a thousand), which is rare. Going back is one setting, and it waits for your word.
