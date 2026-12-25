state: done
started: 2026-12-25 15:20 UTC
heartbeat: 2026-12-25 15:29 UTC
by: 8EgpwrAw
outputs: claude/work-ledger 9f0919fc6 (findings); reviewed claude/swift-screens-trial f3654b362, PR 885

## Plan

Decided: whether PR 885 (`claude/swift-screens-trial` f3654b362) holds as measured and counted; findings in `docs/queue/SWIFT-SCREENS-TRIAL-REVIEW/findings.md`.
1. Protocol pushed before the first counted run: commit order of the page against runs 51797110249 and 51801297363.
2. Rows: the committed rows say what the page says; recompute pass counts, exact fills, hashes against Compose run 51312043180.
3. Mutants: read the verdict path; redo the byte-flip with `verdict.mjs` locally on the committed rows where possible.
4. Lines: count both trials myself by one stated rule (non-blank, non-comment, by file), bindings, sizes from the run artifacts' logs.
5. Arm below its best: Compose (release vs debug, stripped, generated binding choice), Swift (generated header path) — each one checked.
6. Code: nothing outside the brief changed (diff stat against release-v0 base), the simpler form looked for; gate `--quick --no-browser` here.
Ends "ready to merge: branch, commit" (not merged) or fix rows appended with their reviews.

## Resume

2026-12-25 15:22 UTC: plan pushed; read page, rows recomputed (12 visits pass, fill 56/56, sums equal Compose run 51312043180), lines recounted (match); next: redo mutants on run 51801297363's artifact, gate --quick, findings
2026-12-25 15:20 UTC: claimed. Next: the brief.

## Result

Done. No blocker. Ready to merge: `claude/swift-screens-trial`, `f3654b362` (PR 885, not merged). Findings: `docs/queue/SWIFT-SCREENS-TRIAL-REVIEW/findings.md`.
Checked (measured, from the committed rows and run 51801297363's artifact): 12 of 12 visits pass. The fill is 56 exact and 0 inexact. The paint hashes equal Compose run 51312043180's. `verdict.mjs` was rerun here with the same rows. Five mutants were redone, and four turn it red.
Lines were counted again by the page's rule and every figure matches (395 / 195 + 328 shared). With blank and comment lines removed it is 301 against 171 + 280, so the order stays the same.
Code stays inside the brief. The workflow follows the CI rules. The scratch merge onto release-v0 `851d5130c` is clean and the line docs are within their size. `gate.sh --quick --no-browser --parts lab` is green here; the product part needs wasm-pack, which this container lacks. CI ran no check on the tip.
Minors, for the row that gathers them:
m1: the screen check is reported but not gated, so a changed screenshot pixel still passes. The claim holds by the rows.
m2: both apps are linked without dead-code stripping, so the sizes are not shipped sizes.
m3: read literally, the brief's "falls" row on lines (395 against 195) is met too. The verdict should name both readings.
m4: one protocol amendment landed 6 s after the counted run started. It changes a fixture only.
For the owner: the Swift trial holds up. Its numbers are right and nothing was rigged against either toolkit. Two caveats. The app sizes are not shipped sizes. On lines, Swift wins for an iPhone app on its own, but loses when the iPhone is added to an Android app, because every screen is written twice.
