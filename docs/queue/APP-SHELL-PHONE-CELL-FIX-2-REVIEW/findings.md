# APP-SHELL-PHONE-CELL-FIX-2-REVIEW: findings

Reviewed blind (this session wrote none of it): the fix's commits on `claude/app-shell-phone-cell`, `19a140392..df544dc4a`
(`bcfcb8866`, `df544dc4a`; draft PR 844 into `claude/release-v0`), and the ledger's `d62c62aaf`
(`docs/queue/PHONE-PLAN-NATIVE/page.md` §A3), against `docs/queue/APP-SHELL-PHONE-CELL-FIX-REVIEW/findings.md` and the
brief `docs/queue-measure-2026-12-22.md` §APP-SHELL-PHONE-CELL-FIX-2.

**Verdict: no blocker, no major.** B1 and M1 closed; m1, m2 closed. Ready to merge: `claude/app-shell-phone-cell`, `df544dc4a`
for this fix's scope; the same branch carries APP-SHELL-WEBSOCKET-FALLBACK's commits (`54d92e3af..19a140392`), whose row is
still started and whose review is owed, so PR 844 waits on that review before it merges.

## Closed

* **B1.** The plan's A3 (ledger `d62c62aaf`, dated 12-25) quotes 1.90 × (1.71–2.05) at peak, 1.49 × (1.47–1.61) after, the
  processor 1.73 × unchanged, Chrome ÷ the page kept 1.10 × (0.97–1.22): each the same as `client-cost-emulated.md`
  §Recomputed at `df544dc4a` (read). Its table: a kill refutes; above 2.5 × refutes; 2.05 × or under stands; between replaces
  §4's number. The page's §On a phone table at `df544dc4a` gives the same four rows at the same bounds (above 2.5 strict,
  2.05 inclusive, so 2.5 itself is "between" in both): every result has one outcome, in both documents. No other line of
  `page.md` names 2.12 or 1.98 but the dated "first read" clause (grep). The margin 0.45 = 2.5 − 2.05 (*derived*, checked).
* **M1.** `costs_test.py` `test_an_am_kill_of_the_shells_sampled_web_view_counts`. Mutants redone here on `costs.py`
  (14 tests): `(int(f[1]) in pids or …)` → the package clause alone **fails** (1); → the pid clause alone fails (1);
  `in pids` → `not in pids` fails (3); the `stop ` exclusion dropped fails (1). Restored: OK.
* **m1.** The `":" not in` clause removed; restoring it passes every test (equivalent, as the finding said); the
  docstring's line kept.
* **m2.** §What is the arm's names a web view process started during the visit as a limit, labelled *theory*.

## Nothing else changed

`19a140392..df544dc4a` touches `client-cost-emulated.md` (the m2 sentence), `costs.py` (one line), `costs_test.py` (one test),
`docs/lines/app.md` (two lines); `d62c62aaf` touches `page.md` §A3 only. The Chrome figure moved inside the quote the brief
corrects ("nothing else in the plan moves"): it is the same recomputed source and leaving 1.01–1.05 beside 1.90 would have
mixed two readings; accepted.

## Minors

* m1. `docs/app/evidence/routes-compared.md:139` still quotes the first reading, 1.98 × and 1.56 × after, without the
  recomputed figure. No decision table reads it; wording only (§Rules: gathered at the end, no fix row).
* m2. (*theory*, pre-existing) `kills`' package set takes every sampled name; a web view process named with no colon (the
  provider's main process, `com.google.android.webview`) if sampled as the arm's would make every `am_kill` of a
  `com.google.android.webview:*` process count by package, against "the web view's processes by pid only". Not seen in the
  emulator's rows (every web view name has a colon; read); minor until a phone's rows show such a process.

## Gate

`scripts/gate.sh --brief` on `df544dc4a` merged `--no-ff` onto `claude/release-v0` `2b7610d05` (scratch tree): stopped at its
prerequisites, no `transport_wasm_bg.wasm` (no wasm32 target in this container): log `gate.log` here. Run here instead:
`comment_budget.sh` ok; every line doc within 12 288 bytes (`app.md` 4 989); `lab/app-client-cost` tests OK. CI did not run on
`df544dc4a` (no check runs on the commit). The full gate is owed on PR 844.
