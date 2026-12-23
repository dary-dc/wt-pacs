state: done
started: 2026-12-23 09:59 UTC
heartbeat: 2026-12-23 10:06 UTC
by: xSY4nNRn
outputs: docs/queue/APP-TRIAL-COMPOSE-REVIEW/findings.md on claude/work-ledger; PR 734 not merged; APP-TRIAL-COMPOSE-FIX and its review appended

## Plan

Decided: whether PR 734 (`claude/app-trial-compose` 3d25f708c) holds as the trial's result, read blind against its brief, its plan and §Reviews.
Checks, cheapest first: (1) the protocol commit 0b998fb82 precedes the counted run 51293435174 and the rerun 51298676926, and its text is unchanged after
(the rerun's declared change excepted); (2) the committed rows are the runs' artifacts, and 56/56 exact, max |Δ| 0, re-dials, the iOS scale and the line
counts recompute from them; (3) each claim stays inside its fixtures (emulator, simulator, Wi-Fi off/on, iOS change not run); (4) the code: nothing
outside the brief changed against `claude/release-v0` (client/, server/, existing workflows), the workflow obeys §CI machines, `lab/Cargo.lock`
follows the root (the React Native trial's B1), the verdict mutated to show it fails a wrong paint; (5) the simpler form looked for; the line doc's
size on a scratch merge. Blockers append a fix row and its review; else it ends "ready to merge: branch, commit", not merged.

## Resume

2026-12-23 10:03 UTC: 10:40: B1 found: iOS screenshot fits the whole app window drawn at 1170x2532 and scaled to 1179x2556 (mean |d| 0.44 vs the page's fit 1.44), so the page's two view-local candidates do not fit; 5 verdict mutants, 4 killed, the samples one survives (verdict trusts the app's exact). Next: gate on the scratch merge, findings.md, fix rows, done
2026-12-23 10:01 UTC: 10:20: protocol 0b998fb82 before both counted runs, text unchanged after; 30 committed rows = artifacts, sums all check; product WASM recompute: digests of 0/28/38, every kept paint 0 differ (12 visits), Android rerun screen 0, iOS 2310696 differ as stated; lab lock follows root; comment budget, links, personal paths, line doc 9240 B on scratch merge. Next: code read (lib.rs, Kotlin, Swift, run.sh), verdict mutants, iOS scale cause, findings
2026-12-23 09:59 UTC: claimed. Next: the brief.

## Result

PR 734, `claude/app-trial-compose` at `3d25f708c`, read blind; not merged. Findings: `docs/queue/APP-TRIAL-COMPOSE-REVIEW/findings.md`.
Held: protocol `0b998fb82` before every run, its text unchanged after; the 30 committed rows byte-identical to both runs' artifacts, every `sums.txt` line checks; nothing in `client/`, `server/` or an existing workflow changed; the workflow obeys §CI machines; `lab/Cargo.lock` follows the root (the React Native trial's B1 not repeated).
Recomputed (measured, `recompute.mjs`): the product's WASM decoder on the run's `dbts_a1.sbnd` gives frames 0, 28, 38 their digests; in all 12 visits every kept sample file matches its digest and every kept paint equals the reference, 0 bytes differ; the screen counts as the page gives them.
B1 (blocker): the iOS screenshot does not fit the page's two candidates (the simulator's Metal composition, Compose's placement of the view), which act on the view alone. It fits the whole app window drawn at 1170 × 2532 and scaled to the iPhone 16's 1179 × 2556, mean |Δ| 0.44 against the page's own fit 1.44 (derived, `fit.py`, 4 of 4 visits). Theory: the hand-linked `.app` runs in an older iPhone's compatibility size, a cause of ours and in reach. So "nothing of ours known at fault" does not hold.
m1: the verdict trusts the app's own check of the kept samples (one mutant of 5 survives; results unchanged). m2: this branch and PR 720 conflict on `lab/Cargo.toml`, `lab/Cargo.lock` and the line doc. m3: two files copied from the React Native trial. n1: Gradle is 82 lines, not 80.
Appended: APP-TRIAL-COMPOSE-FIX (the screen's size recorded, the build fixed if it is the cause, iOS visits repeated, the page corrected in place) and its review.
Not run: `scripts/gate.sh` (the container lacks the WASM client's build). Its comment budget, line-doc size, links, personal paths, lab-absence and lab-lock checks were run on the merged tree. No line doc changed (no branch of this row's own).
In plain words: the Compose app's results are real. I re-decoded the images myself, and every image the app drew matched our reference exactly on both systems. On Android the screen matched too. The one open point, a slightly enlarged picture on the iPhone simulator, looks like our own build's fault, not Compose's or the simulator's: the whole app appears drawn for an older iPhone's screen and stretched to fit. A short fix row checks that and corrects the page.
