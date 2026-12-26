state: done
started: 2026-12-26 00:16 UTC
heartbeat: 2026-12-26 01:12 UTC
by: tCodTZGi
outputs: claude/viewer-scroll-hold-fix-review, 30860b64d; reviewed PR 928 at bd8ae0277 (not merged); rerun 51869730547

## Resume

2026-12-26 01:00 UTC: rerun 51869730547 still in its visits (01:00); next as before
2026-12-26 00:45 UTC: rerun 51869730547 still in its visits; next as before
2026-12-26 00:31 UTC: findings pushed (docs/queue/VIEWER-SCROLL-HOLD-FIX-REVIEW/findings.md); rerun 51869730547 in its visits; next: copy its artifact to that folder, add §Rerun, done
2026-12-26 00:30 UTC: waiting on rerun 51869730547 (gh api repos/dary-dc/wt-pacs/actions/runs/51869730547); offline checks done, findings to write in docs/queue/VIEWER-SCROLL-HOLD-FIX-REVIEW/findings.md
2026-12-26 00:20 UTC: offline checks done: page before run (f1331fda4/351fe722f < run at 4f6626fe5), artifact = committed rows, read recomputed identical, every number of §Results recomputed, arms in the seeded order; one hold_read mutant survives (callback at a gap's start), main-thread rAF slows while scrolling unreported. Next: read rerun 51869730547 (gh api runs/51869730547), findings, done
2026-12-26 00:18 UTC: 5fce842b7 on claude/viewer-scroll-hold-fix-review: rerun of the tools unchanged, 2 rounds, workflow viewer-scroll-hold-review; next: offline checks, then read its artifact
2026-12-26 00:17 UTC: claimed; reviewing PR 928 at bd8ae0277: page before run, rows recomputed, interleaving, code and mutants; next: rerun the empty-page control on claude/viewer-scroll-hold-fix-review (own workflow)
2026-12-26 00:16 UTC: claimed. Next: the brief.

## Result

Done, no blocker. PR 928 (`claude/viewer-scroll-hold-fix` at bd8ae0277) holds: the hold LINK-IPHONE-LEAN reported was the probe's MessageChannel, not the viewer. Not merged (the brief: not merged); for the merge rule it would read ready to merge: claude/viewer-scroll-hold-fix, bd8ae0277, once PR 923's content is in claude/release-v0 (its gate is red only on product_test.sh, from PR 923; LINK-IPHONE-LEAN-FIX owns it).
Checked: protocol f1331fda4, amended 351fe722f, both before the counted run 51860602448 at 4f6626fe5; its artifact is byte-identical to the committed rows; read.txt recomputed byte for byte, and every number of §Results recomputed by an independent reader; the arms and phases ran in the seeded orders the page names, 36 of 36 painted. No before arm was owed: nothing was removed. Only lab files, a new workflow, the page and the line doc changed. Five of six hold_read mutants caught.
Rerun of the empty-page control (measured, behaviour only): run 51869730547 on claude/viewer-scroll-hold-fix-review 5fce842b7, the same tools, 2 rounds, iOS 26.2/26.4/26.5 simulators, dbts_a1 on demand, scripted wheel and slider; 24 visits, all painted. The channel loop waits 0.17–0.66 on the empty page; the window loop finds it free 0.96–0.99, and the viewer holding 0.05–0.09 while scrolling; the page's JS at most 2.2 %. The verdict repeats.
M1: while the viewer scrolls, the page's frame loop slows though its main thread is free (rAF 52–258 frames a 5 s phase, p95 40–695 ms, against 155–300 on the empty page): VIEWER-SCROLL-FRAMES-IOS and its review appended. m1 (a mutant survives: a callback at a gap's start), m2 (the decision table and P3 kept the first criterion), m3 (the remainder is "not in a timed callback", not the engine's measured). Findings: docs/queue/VIEWER-SCROLL-HOLD-FIX-REVIEW/findings.md.
Limits: simulators on shared Mac runners, scripted events, one series; no phone's time. scripts/gate.sh not run here.
In plain words: the earlier alarm about our viewer keeping the iPhone busy was the meter's fault, and a second run confirms it; the viewer's own code is a sliver of the time. One new question: the page's screen refreshes slow down while scrolling even though nothing is busy, and a row now checks whether the picture you see slows with them.
Owner: none asked.
