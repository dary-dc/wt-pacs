state: done
started: 2026-12-22 18:07 UTC
heartbeat: 2026-12-22 18:11 UTC
by: eZg8q8fv
outputs: findings docs/queue/PHONE-CONTROLLER-CELL-REVIEW/findings.md; fix rows ledger 4de4e4100; PR 653 not ready

## Plan

Blind review of PHONE-CONTROLLER-CELL (by eZg8q8fv; the work by 9Lv2dwPT) by §Reviews of `queue-measure-2026-12-22.md`.
Decided: no merge (row says not merged); ends "ready to merge: branch, commit" or fix rows plus their reviews.
Measurement half (Sitting C on `docs/queue/PHONE-SHORT-SITTING/page.md`): no counted run yet, so check the page is a complete
pre-registration (decision, outcomes, predictions with refutations, rule, fixtures) and pushed before any run; the theory's
sources quoted verbatim; arms at their best (each controller's server as the product runs it); the rule decidable from the rows the tools write;
the data budget recomputed.
Code half (PR 653, `claude/phone-controller-cell`): the tests rerun (viewer_cells, controllers, phone_test), the mutants redone,
diff against `claude/release-v0` limited to the brief (cell C, controllers.py, m1-m3), the simpler form looked for, comment budget.
Checked by: commands' output quoted in `docs/queue/PHONE-CONTROLLER-CELL-REVIEW/findings.md`.

## Resume

2026-12-22 18:10 UTC: 2026-12-22 18:35 UTC: read page Sitting C (ledger da2c5ecc5) and PR 653 daec7367f; tests rerun 48/5/35 pass; 17 mutants redone, 3 survive (EARLY_S both ways, min start); found B1 rule's 'not higher' guard is absence of evidence, B2 across_switch splits at return not issued (README/page say issued). Next: gate --quick on the branch, findings.md, fix rows appended to the queue file, done.
2026-12-22 18:07 UTC: claimed. Next: the brief.

## Result

Done 2026-12-22, blind review: **not ready to merge**; PHONE-CONTROLLER-CELL-FIX and its review appended (ledger 4de4e4100). Findings: `docs/queue/PHONE-CONTROLLER-CELL-REVIEW/findings.md`.
Read: §Sitting C (ledger 7e71ee8c4, da2c5ecc5), PR 653 at `claude/phone-controller-cell` daec7367f. Sources checked verbatim; B5 (`0e3174c89`) has all three controllers and telemetry, arms at the product's flags; 39 opens, 3.5 GB, 13.9 / 19.3 GB and the 10-of-12 sign threshold recomputed; scope inside the brief.
B1: the rule's "neither F nor J higher" passes a candidate slower in 9 of 12 pairs by any margin, so `bbr-bound` could be proposed on R while slower; fix: bound the median ratio too, re-push the rule before any row.
B2: README and page say a wait asked between a switch's `issued` and return counts after it; `across_switch()` splits at the return and never reads `issued` (shown: a 2 400 ms wait lands in "before the switch").
Minor: m1 `EARLY_S` and the min start untested (3 of 17 mutants survive); m2 28 B headers on IPv6 (48 B); m3 no clock-offset check for the join; m4 `--most-mb 3200` under the derived 3.5 GB.
Tests rerun: viewer_cells 48, controllers 5, phone_test 35 pass; comment budget ok. Not run: gate past its WASM prerequisite (no wasm32 target; log here); no CI on the branch. Fixtures: one cloud container, fakes only; nothing on a phone or the lab host. Line doc not touched: the branch is the work's, the fix row updates it.
For the owner: the evening's plan is sound, but its rule could adopt a setting slightly slower for readers, and a promised Wi-Fi-switch correction is not yet in the code; both are queued as one small fix with its review.
