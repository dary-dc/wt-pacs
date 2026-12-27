state: done
started: 2026-12-27 08:28 UTC
heartbeat: 2026-12-27 08:35 UTC
by: 4EMqJBye
outputs: docs/queue/VIEWER-PAGE-CACHE-HOLD-FIX-2-REVIEW/findings.md (a3bf2b5a87); ready to merge claude/viewer-page-cache-hold-fix-2 79ff9f7824, PR 1066

## Resume

2026-12-27 08:31 UTC: rows reread: artifact 17963661783 byte-identical to both committed tsv, seed order matches, 30/30 each arm no refusal; stand-in mutant redone here (Chromium 159): listeners back 0 of 5 tap/key, fix-2 5 of 5. Next: check.mjs --leave on the product viewer, fix-2 and mutant, in /home/user/fix2
2026-12-27 08:29 UTC: claimed; reviewing claude/viewer-page-cache-hold-fix-2 at 79ff9f7824 (diff from 82a68ffc00). Next: rows from run 52076957224's artifact, the listeners' mutant (touch-during-leave.mjs and check.mjs --leave), findings in docs/queue/VIEWER-PAGE-CACHE-HOLD-FIX-2-REVIEW/
2026-12-27 08:28 UTC: claimed. Next: the brief.

## Result

Done, no blocker. Ready to merge: claude/viewer-page-cache-hold-fix-2, 79ff9f7824 (draft PR 1066 into claude/release-v0; it carries PR 1065, close 1065 once 1066 is merged).
Rows: run 52076957224's artifact 17963661783 byte-identical to both committed tsv; 60 rows, 0 of 30 refused and 30 of 30 restored in each arm (da2e3de60c, 69dcea3762); the order is seed 20261229's shuffle; touch 30/30 tap and key; protocol a24f2921b5 pushed before the first counted row. Measured on GitHub ubuntu-24.04, Chromium 141, loopback, one page at a time. Behaviour only.
Mutant redone here (Chromium 159, loopback, ts client): the listeners from da2e3de60c put back, check.mjs --leave red (the viewer reloaded, not at the next page), touch-during-leave.mjs 0 of 5 tap and key; fix-2 green 3 of 3 runs and 5 of 5.
Nothing else changed: nine files, all the brief's; the viewer starts no navigation that does not unload (list link, credit link, the report's blob a.download, which fired no beforeunload on Chromium 159, checked here).
Gate: CI run 52078817156 on PR 1066's merged tree green (product, lab, native, parts, deploy); no local full gate run here.
Findings: docs/queue/VIEWER-PAGE-CACHE-HOLD-FIX-2-REVIEW/findings.md. No line doc touched (the output branch is the fix's, not this row's).
For the owner: the second fix only removes the "reload when touched" net. Rechecked from GitHub's own files: the place is still given back every time and a tap lands on the next page; putting the net back makes the gate fail. Ready to merge.
