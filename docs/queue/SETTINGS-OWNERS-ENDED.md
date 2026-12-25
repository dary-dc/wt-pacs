state: done
started: 2026-12-25 17:25 UTC
heartbeat: 2026-12-25 17:49 UTC
by: 2tLu6exf
outputs: claude/release-gather-9, 1e306505f, PR 892

## Resume

2026-12-25 17:40 UTC: Still waiting on CI for 1e306505f (gate product/lab/native, deploy); background poll running. Then ledger.py done.
2026-12-25 17:30 UTC: PR 892 body updated. Waiting on CI for 1e306505f (gate product/lab/native, deploy). Then ledger.py done.
2026-12-25 17:29 UTC: 1e306505f on claude/release-gather-9: rule, owners, docs, line docs; hand steps green but check_links (3 links in two docs/ queue pages, also on the release tip?). Next: PR 892 body, read CI on 1e306505f.
2026-12-25 17:28 UTC: 12244384a: tree-only owner rule, owners reassigned, §Guard corrected, checks logged. Next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/SETTINGS-OWNERS-ENDED/gate.log, then line doc, PR 892 body, CI read.
2026-12-25 17:27 UTC: 7b7239eb8: release tip 9c7399ff8 merged into claude/release-gather-9 (client.md conflict joined). Next: tree-only owner rule in scripts/unset_settings.sh and docs/what-the-product-runs.md §Guard (row-shaped owner accepted, no ledger read), owners SIMPLIFY-NOW->SIMPLIFY-NOW-REST, UNCALLED-CODE->RELEASE-GATHER-10, mutate, gate, update PR 892.
2026-12-25 17:25 UTC: claimed. Next: the brief.

## Result

Done. `claude/release-gather-9` `1e306505f`, draft PR 892 updated. CI green on it (run 51822014312: gate product, lab and native; deploy).
First, release tip `9c7399ff8` (PRs 854 and 893) was merged in at `7b7239eb8`. One conflict in `docs/lines/client.md` was resolved by keeping both sides' lines.
Rule (`12244384a`): `scripts/unset_settings.sh` no longer reads the work ledger. An owner is an operator page that exists, or a queue row's name (its form checked).
Owners moved: SIMPLIFY-NOW's six to SIMPLIFY-NOW-REST, UNCALLED-CODE's eight to RELEASE-GATHER-10. `docs/what-the-product-runs.md` §Guard is corrected in place, and the queue names are out of that doc.
Checked (measured, this container; the fixture is the tree itself), in `docs/what-the-product-runs/guard-checks.log`:
- green as committed, and green with an owner set to a done row, which was red before this change;
- red with an owner line removed, with an owner that is neither a row's name nor a page, and with a page that is missing;
- the mutant that accepts any owner lets the not-a-row case through;
- the old script on the same tree is red on the 14 settings.
Gate: `scripts/gate.sh` stops at its prerequisites here (no WASM client build), so the steps were run by hand: the comment budget, the guard, the line-doc size (trimmed) and the link test are green. `check_links.py` reports 3 unresolved links in old queue pages, the same 3 on the release tip, so not from this change. CI ran the full gate green.
What it no longer catches: a setting owned by a row that has ended, or never existed. Catching that falls to the reviewer of the removal.
For the owner, in plain words: the check that every setting has someone responsible had been reading the task list. Whenever a task finished before its code cleanup landed, a branch that had passed turned red without any change to it. Now the check reads only the code. The cost is that it can't tell when the named task is already finished.
