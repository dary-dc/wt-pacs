state: done
started: 2026-12-26 15:01 UTC
heartbeat: 2026-12-26 15:06 UTC
by: wg7hVUbE
outputs: review of claude/quiet-wifi-page-keeps-asks 10d57a15f, PR 979; docs/queue/QUIET-WIFI-PAGE-KEEPS-ASKS-FIX-REVIEW/review.md

## Plan
Blind review of the fix on `claude/quiet-wifi-page-keeps-asks` c63ecd139..10d57a15f (PR 979) by §Reviews and its brief.
1. CI: read the gate's check runs on PR 979's tip by its number (gh api pulls/979, then check-runs on its head sha).
2. Clauses: read the dispatch-rig diff against the brief's contract (owed frames and ask stay owed, dialled redialMs apart, arrive once a dial opens); rerun the ts rig; restore the failure path in downloader.js and see each rewritten clause fail; the removed clause's reason checked.
3. Docs: the three named docs corrected in place and dated; nothing outside the brief changed (diff stat).
4. End: "ready to merge: branch, commit" or fix rows; findings in the Result; not merged.

## Resume

2026-12-26 15:05 UTC: tip ts dispatch 287/287 here; mutant A (release downloader.js) fails all 3 rewritten clauses, 6 checks; mutant B (fail after tries in one resume) fails 2 clauses. Next: removed clause, spacing mutant, docs read, merged-tree check
2026-12-26 15:01 UTC: CI on 10d57a15f green (gate-passed 160665521166); next: diff read, ts rig rerun, mutants
2026-12-26 15:01 UTC: claimed. Next: the brief.

## Result

Done, blind. Ready to merge: claude/quiet-wifi-page-keeps-asks, 10d57a15f (PR 979, into claude/release-v0). Not merged.
CI read by the PR's number (*measured*): on head 10d57a15f, gate-passed 160665521166 and gate (product) 160659322356 succeeded, along with lab, native, parts and deploy. Dispatch: ts 287/287, wasm 82/82. release-v0 has not moved past the merge base 2c2fc1849.
Clauses (*measured*, ts rig, headless Chromium, fake transport, this container): the tip passes 287/287. Mutant A, the release's downloader.js with its failure path, fails all three rewritten clauses (281/287). Mutant B, the failure after tries within one resume, fails the fill and ask clauses (283/287). Mutant C, no wait between dials, fails the spacing check. The removed clause has nothing left to state, so its removal is agreed. The wasm rig was not run here because wasm-pack is absent; CI ran it.
Scope: five files, the brief's three docs corrected in place and dated. The merge onto release-v0 is clean, and the comment budget and line-doc sizes pass.
Minors (no fix row): m1, ARCHITECTURE.md:1708 still says "now `tries` ends it". m2, aFrameBetweenDeathsGivesTheRedialsBack is named for the removed count and no longer tells the new code from the old.
Details: docs/queue/QUIET-WIFI-PAGE-KEEPS-ASKS-FIX-REVIEW/review.md.
For the owner: the fix is right. The tests now check that the page keeps dialling and gets every frame once a network is back. Each test fails when the old give-up code is restored, and CI is green on the PR. Two small wording leftovers do not block the merge.
