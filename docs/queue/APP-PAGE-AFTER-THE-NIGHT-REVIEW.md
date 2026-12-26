state: done
started: 2026-12-26 12:13 UTC
heartbeat: 2026-12-26 12:22 UTC
by: 4krQpiTz
outputs: review of claude/app-order-again 7716ec4d5, PR 944; docs/queue/APP-PAGE-AFTER-THE-NIGHT-REVIEW/findings.md

## Plan

Decided by the brief: a blind review of `claude/app-order-again` `fecec160c..7716ec4d5` (PR 944), no merge.
1. The new table (README §What our transport brings): each cell's number found in the page it cites, at its commit, with the same label and fixture; misses listed.
2. APP-ORDER-AGAIN-REVIEW m1–m7 and PAGE-KEPT-WHOLE-FIX-REVIEW n1–n4 each read as closed or not.
3. The night's results put in with label and fixture; sentences they contradict corrected in place, not dropped; B and C named with their work where the iPhone refutes A; no verdict.
4. Nothing outside the brief changed (the diff's three files); links resolve (check_links.py), comment budget, line-doc size on a scratch merge onto `claude/app-docs-gather`.
Ends "ready to merge: branch, commit" or the fix rows and their review.

## Resume

2026-12-26 12:20 UTC: 12:45 UTC: table cells checked against cited pages (notes in session); m1-m7, n1-n4 read closed; links and line-doc size checked on scratch merge onto claude/app-docs-gather 837eb9233; gate --quick --no-browser --parts lab running. Next: README diff for drops, findings.md, done.
2026-12-26 12:13 UTC: claimed. Next: the brief.

## Result

Done, blind, no blocker: PR 944 (`claude/app-order-again` 7716ec4d5, into `claude/app-docs-gather`), not merged. Findings: `docs/queue/APP-PAGE-AFTER-THE-NIGHT-REVIEW/findings.md`.
Checked: each cell of the new table was read in the page its Sources name, at the branch tips fetched 12-26 ~12:20 UTC. All but two cells match their page's number, label and fixture. APP-ORDER-AGAIN-REVIEW m1–m7 and PAGE-KEPT-WHOLE-FIX-REVIEW n1–n4 are closed where they sat. Contradicted sentences are corrected in place. B and C are named with their work where the iPhone refutes A. There is no verdict.
Only the three docs files changed. A scratch merge onto `claude/app-docs-gather` (837eb9233) is clean, and the line docs are within size. `check_links.py` has one unresolved path more than the base, and that path was already there before this diff. The gate passed `--quick --no-browser --parts lab` on the merge (`gate.log`). The product and native parts were not run, and CI did not run.
Minors for APP-STUDIES-GATHER (none changes a sign): M1, away and back says the server's session ends "after 60 s", where its page says 30 s of silence. M2, Wi-Fi back in a fill is "not decided" in §9, not "within 0.1 s". M3, the iPhone's lone-frame cell says "every way" waits for the main thread, against the data channel row. Also m1, the WebKit path-event claim cites the wrong page; m2, both silent-Wi-Fi fixes are now reviewed; m3, the links name branches, not commits.
Plain words: the owner's new table says what its sources say, with three small slips to fix when the studies are gathered. One time is given as 60 s where its page says 30, one tie is firmer than its test decided, and one iPhone cell forgets the one door that skips the busy thread. None of them changes what our own connection gains or costs.
ready to merge: claude/app-order-again, 7716ec4d5
