state: done
started: 2026-12-25 19:32 UTC
heartbeat: 2026-12-25 19:39 UTC
by: KUvKbiiY
outputs: docs/queue/RELEASE-GATHER-10-REVIEW/findings.md; PR 912 at 8d193d9c8 ready to merge, not merged

## Plan

Blind (§Reviews of `docs/queue-measure-2026-12-22.md`), on `claude/release-gather-10` `8d193d9c8` (PR 912), base `claude/release-gather-9` `1e306505f`.
1. Each merge (894 `1fd30a51b`, 895 `32f265844`, 887 `334b563c9`) read against its parents: the merge's tree equals base + the PR's diff from its merge-base, but for the conflicts named.
2. The non-merge commits (m1 test, settings owners, line docs, link fix) read: nothing outside the brief.
3. m1's test rerun and red with the change reverted (one mutant redone); the settings guard rerun.
4. PR 839 absent (no `askDepth`, no `ask-depth-by-link.md`); `--hold-sessions` present.
5. CI's run 51833852289 read on `8d193d9c8`. The simpler form looked for.
Ends "ready to merge: branch, commit" or fix rows. Findings in `docs/queue/RELEASE-GATHER-10-REVIEW/findings.md`.

## Resume

2026-12-25 19:37 UTC: 19:50 UTC: merges equal their auto-merge but for the named conflicts (controller.js, telemetry.js, client.md), resolutions right; m1 test rerun, 2 mutants killed; guard green and red on two mutants; 839 absent, --hold-sessions present. Next: client suites, comment budget, line-doc size, CI run 51833852289, findings.
2026-12-25 19:32 UTC: claimed. Next: the brief.

## Result

Done, blind review of `claude/release-gather-10` `8d193d9c8` (draft PR 912 into `claude/release-v0`): no blocker. Nothing merged.
Each merge (#894 `1fd30a51b`, #895 `32f265844`, #887 `334b563c9`) is at the commit its review passed, and its tree equals the automatic merge but for the conflicts named. The resolutions are right (controller.js `valueAt` dropped, telemetry.js the release's iOS order).
887's m1 was rerun: green, and red on two mutants. #887's test is red with its change reversed and on two more mutants. The settings guard is green, and red on two mutants.
PR 839 is absent; `--hold-sessions` is present with its test. 30 client suites, comment budget and line-doc size are green by hand; server tests were not run here.
CI run 51833852289 is green on `8d193d9c8`. The scratch merge onto `claude/release-v0` `9c7399ff8` is clean.
Minors: m1 (theory) a future Mac app in WKWebView would show the notice; m2 a product row in `docs/what-the-product-runs.md` still names the moved painter. `docs/queue/RELEASE-GATHER-10-REVIEW/findings.md`.
Fixtures: Linux container (Node), CI's runners; no phone, no lab host; nothing timed.
For the owner: the batch is what its reviews passed, put together correctly. A reader sees one change: the notice for browsers not built on Chromium, which no longer shows inside the iPhone app. CI is green. It is ready for your yes.
ready to merge: claude/release-gather-10, 8d193d9c8
