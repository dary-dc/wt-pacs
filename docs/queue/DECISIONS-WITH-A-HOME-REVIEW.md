state: done
started: 2026-12-23 15:56 UTC
heartbeat: 2026-12-23 15:59 UTC
by: t6cLXQDL
outputs: docs/queue/DECISIONS-WITH-A-HOME-REVIEW/findings.md (ledger a82d7c1f9); PR 756 reviewed, not merged

## Plan

Blind review (this session wrote none of DECISIONS-WITH-A-HOME), documents only. Decided: whether PR 756 (`claude/decisions-with-a-home`
`a1b8c294f`) and the table `docs/queue/DECISIONS-WITH-A-HOME/page.md` do what the brief's plan (1)-(3) asks, nothing outside it.
Checked by: (1) `two-programs.md` read against PR 740's study (`aac8a5790`): each option set aside is there, no figure not in it, the
owner's reasons as given; (2) every table row's cited lines re-read on the branch tip / ledger: the date, the (a)/(b)/(c) label true;
a sample of `docs/` searched for a settled decision the table missed; (3) the ≤5 homes each justified by a (b)/(c) cost, ADR form,
nothing deleted; links resolve (`check_links.py`), comment budget, line-doc size on a scratch merge onto `claude/release-v0`.
Ends "ready to merge: branch, commit" or blockers as findings for DECISIONS-WITH-A-HOME-FIX (already queued, takes them first);
minors listed, no fix row for minors alone.

## Resume

2026-12-23 15:59 UTC: 2026-12-23 15:59 UTC: findings pushed (docs/queue/DECISIONS-WITH-A-HOME-REVIEW/findings.md): B1, B2 to DECISIONS-WITH-A-HOME-FIX; m1-m6. Next: ledger.py done.
2026-12-23 15:56 UTC: claimed. Next: the brief.

## Result

Blind review of PR 756 (`claude/decisions-with-a-home` `a1b8c294f`) and the ledger's `docs/queue/DECISIONS-WITH-A-HOME/page.md`. Everything was read, nothing measured. The findings are in `docs/queue/DECISIONS-WITH-A-HOME-REVIEW/findings.md`.
Verdict: **not ready to merge**. B1 and B2 go to DECISIONS-WITH-A-HOME-FIX, which is already queued and takes them first. No new row is needed.
B1: `on-demand-waits-for-a-goal.md` refers to on demand as `?fill=0`. The product has refused `?fill=` since 12-22 (`client/view/presets.js`:16 and its test), and the owner said "no aliases" on 12-15.
B2: a stale line the sweep missed. `defaults.md`:167 and :212 still list `?fill=0` and `?window=v0` as aliases.
What holds:
  - `two-programs.md` matches the deployment study (`aac8a5790`) option by option and repeats none of its figures.
  - The owner's quotes are verbatim, and each of the four homes answers a cost named in the table.
  - 12 table rows were re-read at their cited lines on `987a442d2`, and each says what the table says.
Checks on a scratch merge onto `claude/release-v0` (`0704e0b2e`, no conflict): the 3 unresolved links all come from the base, the comment budget passes and the line doc is under its size limit.
The full gate stops at its prerequisites because the WASM client is not built here. No CI ran on the branch either, since `gate.yml` covers neither the branch nor PRs into `claude/release-v0`.
Minors m1–m6 are in the findings: a wrong commit cited for the hardware decoder's pre-registration, an unlabelled *derived* claim, PR 740's link back to the ADR that no row owns, the CI remark in the row's own result, a dropped source and an off-by-one line number.
For the owner: the four new decision pages are right in substance. One of them tells readers to use a link the product no longer accepts, and another page still lists those old links as valid. The fix row already queued corrects both before anything merges.
