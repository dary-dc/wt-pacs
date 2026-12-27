state: done
started: 2026-12-27 04:09 UTC
heartbeat: 2026-12-27 04:15 UTC
by: 3m3pFSFK
outputs: docs/queue/VALDI-TRIAL-REVIEW/findings.md; reviewed claude/valdi-trial e6620ed15, PR 1040; not merged

## Plan

Blind review (§Reviews) of claude/valdi-trial at e6620ed15 (PR 1040 into claude/valdi-our-view); not merged.
1. Protocol: e5a6bd1b4 and amendment e14b8a8a3 pushed before the first counted run (commit times vs the runs' head SHAs and created_at).
2. Rows: the raw rows under docs/app/evidence/valdi-trial/ are what the page says; recompute 13/13 read-backs, slider slices, threads, leave-return, from the rows with our own script.
3. The brief's extra: is the picture checked drawn by our surface, or by a copy (a snapshot, a CPU buffer, the reference itself)? Read the read-back path in core/src/lib.rs, PainterView.kt, SCValdiTrialView.m and verdict.mjs.
4. Claims inside the fixtures (emulator/simulator, behaviour only; Valdi main not 1.0.0; Android rotation not shown); costs (lines, minutes) recomputed from the tree and the run's step times.
5. Code: nothing outside the brief changed (diff vs base outside lab/valdi-app, docs, the workflow); workflow per §Rules (push to own branch, contents: read, pinned actions, no secret).
6. Simpler form looked for; mutants: break the verdict script (e.g. a tolerance) and show it fails on the committed rows.
Checked by: commands rerun here (no phone, no lab host); findings in docs/queue/VALDI-TRIAL-REVIEW/findings.md; ends "ready to merge: branch, commit" or fix rows appended.

## Resume

2026-12-27 04:14 UTC: 2026-12-27 04:14 UTC: reviewed e6620ed15: read-backs re-derived from rgba.sha256 (65/65 = reference), screenshots vs reference exact, no copy; series mutant killed; findings next in docs/queue/VALDI-TRIAL-REVIEW/findings.md, then fix rows appended, ledger done.
2026-12-27 04:09 UTC: claimed. Next: the brief.

## Result

Done, blind, not merged: claude/valdi-trial at e6620ed15 (draft PR 1040 into claude/valdi-our-view). No blocker; one major, six minors; fix rows appended (VALDI-TRIAL-FIX, VALDI-TRIAL-FIX-REVIEW). Findings: docs/queue/VALDI-TRIAL-REVIEW/findings.md.
No copy: the kept bytes are read from the swapchain texture just drawn, before present; every kept row says "from":"surface"; the system screenshot after Add, cropped at the view's reported origin, equals paintReference exactly (Android 788x788, iOS 900x900; 0 bytes differ), the row above differs.
Recomputed: 65 of 65 read-back hashes (rgba.sha256) equal the reference over the three runs; slider, touch, leave-return and rotation counts from rows.jsonl as the page; committed rows byte-identical to run 52027598062's artifacts; 1 496 lines and 44-86 min build reproduced. Series test passes, its mutant fails; recompute mutant fails.
M1: routes-wide-search.md §7 item 4 (refuted by the trial: store.js needs ES2019, not just CommonJS), its "specified, not run" trial paragraph and limits, and routes-by-channel.md l.46/l.176 left uncorrected in place.
m1 planner amendment pushed 14 s after run 52011607670 was asked (page says 21:40, "before its first counted run"); no run had returned the line. m2 iOS job red at its own planner step (log stream), unsaid. m3 dead stale copy modules/valdi_trial/src/store.js. m4 viewFactory fix unlabelled theory. m5 line doc 44-70 min, no PR number. m6 verdict.mjs screen check not bound to the latest surface.
Fixtures: one Android 16 emulator (SwiftShader) and one iOS 26.5 simulator, GitHub runners, behaviour only; Valdi main 2b02652b8. Gate --quick stops at prerequisites (WASM unbuilt); comment budget, line-doc size, links (same 3 as base) by hand; CI's gate did not run.
For the owner: the trial holds and its picture is truly our painter's; one more round fixes the earlier research page, which still states as open what the trial settled.
