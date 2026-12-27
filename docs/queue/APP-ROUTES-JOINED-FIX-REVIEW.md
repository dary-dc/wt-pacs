state: done
started: 2026-12-27 07:50 UTC
heartbeat: 2026-12-27 07:55 UTC
by: DVDot4gX
outputs: review only, claude/app-routes-joined adf75e17c not merged, PR 1064; findings docs/queue/APP-ROUTES-JOINED-FIX-REVIEW/findings.md

## Plan

Decided: a review only, nothing merged (the row says not merged). (1) The fix's diff `git diff <parent>..adf75e17c` on `claude/app-routes-joined` read whole; every changed line mapped to B1-B5 or a named minor, anything else a finding. (2) B1: every cell and viability word before §Results opened against `features-by-theory.md` (by its key) or the official source it quotes; a trial as the source is a blocker. (3) B2-B5 each checked at its source (the trial's page, the paint rows, the flick and drag-fix branches, `pieces-of-work.md`). (4) `grep -n lines` on the README; the link and line-doc size steps on a scratch merge onto `claude/app-docs-gather`. Findings in `docs/queue/APP-ROUTES-JOINED-FIX-REVIEW/findings.md`; ends "ready to merge: branch, commit" or fix rows appended to the queue file.

## Resume

2026-12-27 07:55 UTC: findings pushed (docs/queue/APP-ROUTES-JOINED-FIX-REVIEW/findings.md), FIX-2 and its review appended. Next: line doc on claude/app-routes-joined, ledger.py done --state done.
2026-12-27 07:52 UTC: 07:58 plan pushed; fix diff 941335e82..adf75e17c read (README and line doc only); cells checked against features-by-theory.md keys. Next: B2-B4 at their sources (probe.md, shell-capacitor/react-native paint lines, rust-app-flick vs drag-fix), then findings.
2026-12-27 07:50 UTC: claimed. Next: the brief.

## Result

Done 2026-12-27: blind review of `claude/app-routes-joined` at `adf75e17c` (PR 1064). Ready to merge: no; APP-ROUTES-JOINED-FIX-2 and its review appended. Findings: `docs/queue/APP-ROUTES-JOINED-FIX-REVIEW/findings.md`.
B1 to B5 closed at their sources. Every changed cell before §Results was opened at its `features-by-theory.md` key, and each word matches. Route 0's Android run is named as a stand-in (`probe.md` l. 16, 82). The Android paint's failure is read from `shell-capacitor.md` l. 227–229 and `shell-react-native.md` l. 283. The all-Rust row matches the flick branch's l. 258 and 377–381; the drag-fix branch's app lacks the flick's `TouchArea`, and neither branch holds the other. No line count is left as a cost.
Nothing else changed but the minors named, with one exception, which is blocker N1.
N1: React Native's no-web-view trial (`react-native-runs-the-page.md` §11) was taken out of the C table and not put in §Results. The README no longer links that reviewed page.
N2: the plain words say every no-page way is "possible by their documents". The table says MAUI and all Rust on the iPhone, and Valdi on both, are not known.
Minors m1 to m5 (one of them new: "only Tauri adds a link") are in the findings.
Checked on a scratch merge onto `claude/app-docs-gather`: line docs within 12 288 bytes (`app.md` 12 275); links 3 unresolved, all already on the target. The rest of the gate was not run, and CI did not run.
The line doc on `claude/app-routes-joined` was not touched. It is another row's branch, and it has 13 bytes left.
In plain words: the fix does what was asked. Each way is now called possible on the platforms' own documents, and our tests are listed after them. Two slips remain. One React Native test fell off the page when the cells were rewritten. The closing summary says every way without a web page is possible, but on the iPhone three of them are still unknown. Both are a few lines to fix.
