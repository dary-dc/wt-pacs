state: done
started: 2026-12-25 18:52 UTC
heartbeat: 2026-12-25 19:30 UTC
by: dR6LXPzf
outputs: claude/release-gather-10, 8d193d9c8, PR 912

## Plan

From `claude/release-gather-9` `1e306505f` (PR 892 not merged; reviewed ready by SETTINGS-OWNERS-ENDED-REVIEW) on `claude/release-gather-10`.
1. Merge `--no-ff`, each at its reviewed commit: 894 `1fd30a51b` (touches controller/view, before 895), 895 `32f265844`, 887 `334b563c9`; conflicts as the union, named.
2. `scripts/settings-owners.txt`: drop the rows of settings 894/895 remove; the settings guard green.
3. 887's m1: the notice is not shown in the app's own web view; the simplest test (the page learns it runs in the app the way the app already says so), mutated.
4. PR 839 absent, `--hold-sessions` present; line docs within size; `scripts/gate.sh --brief`; draft PR into `claude/release-v0`; CI's gate read by run number.
5. PR body opens with what a reader sees change. Result with the plain-prose explanation.

## Resume

2026-12-25 19:16 UTC: waiting on CI run 51833852289 (PR 912 at 8d193d9c8); then result and ledger.py done
2026-12-25 19:06 UTC: CI run 51832863838 red on check_links: 5 paths to client/paint/painter.js in gather 9's pages, moved by #894; fixed at 8d193d9c8. Next: CI's rerun on PR 912, result
2026-12-25 18:58 UTC: draft PR 912 opened at 8c9ff0da8; gate stops at prerequisites (no WASM), steps by hand green; next: server tests (running), CI on PR 912, result
2026-12-25 18:56 UTC: m1 done b5f065a62 (3 mutants killed); owners rows d: next line doc trim, gate --brief, PR, CI
2026-12-25 18:53 UTC: 894, 895, 887 merged --no-ff on claude/release-gather-10 d7b998799 (conflicts: controller.js valueAt dropped, HEAD's ledger comment kept; telemetry.js browserOf takes the release's iOS Version-first order; client.md union). Next: 887 m1 (no notice in the app's web view), settings-owners rows, gate, PR
2026-12-25 18:52 UTC: claimed. Next: the brief.

## Result

Done. `claude/release-gather-10` `8d193d9c8`, draft PR 912 into `claude/release-v0`, built on #892's reviewed `1e306505f` (not yet merged). Nothing merged into the release.
#894 `1fd30a51b`, #895 `32f265844` and #887 `334b563c9` are each merged `--no-ff`. Conflicts were resolved as the union: `valueAt` is removed and the release's `ledger()` comment kept; `browserOf` is kept with the release's iOS `Version/`-first order; the line docs keep both sides.
A conflict no merge showed: #894 moved the second painter to `lab/painter/`, but #892's pages still named its old path. CI's link check went red (run 51832863838); five paths fixed.
887's m1: an iOS agent with no `Safari/` gets no notice (measured: the lab iOS shell's agent, simulator iOS 18.6 and 26.2). Android's WebView already names Chrome. Three mutants are killed (`docs/queue/RELEASE-GATHER-10/mutants.txt`). Limit: other apps' in-app views on iOS get no notice either.
Settings owners: the seven settings removed by #894 and #895 leave with their lines. The four that are kept and that no PR here removes are now owned by the pages that keep them. The guard is green, and red with a line removed or pointed to a missing page.
PR 839 is absent; `--hold-sessions` is present. CI gate run 51833852289 is green on `8d193d9c8` (product, lab, native, deploy). Locally, `scripts/gate.sh` stops at prerequisites (no WASM). The steps run by hand are green: comment budget, guard, line-doc size, seven client node suites, and series-server tests (194 passed).
Fixtures: Linux container, CI's runners; no phone, no lab host; nothing timed.
For the owner: this is one more batch for one yes. A reader sees one change: a notice on browsers not built on Chromium, which no longer shows inside an app. Everything else removes code and settings nothing uses. CI is green. RELEASE-GATHER-10-REVIEW is next.
