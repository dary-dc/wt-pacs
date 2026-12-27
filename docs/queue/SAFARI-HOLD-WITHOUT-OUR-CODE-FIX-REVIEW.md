state: done
started: 2026-12-27 01:08 UTC
heartbeat: 2026-12-27 01:12 UTC
by: Ax8hAF79
outputs: claude/safari-hold-whose-fault 703988b51, PR 1015 (reviewed, ready to merge)

## Plan

Decided: a blind review of `claude/safari-hold-whose-fault` 703988b51 (PR 1015) against the fix brief and findings B1, m1-m6.
(1) B1's counts recomputed: run `surface_refusals.py` and also an independent grep of the committed `stacks/*-log.txt`, per round, arm, image, browser; compare with the page's table.
(2) The hand-off's rows (`bitmap-hand-off.md`, PR 796) and §17's bitmap rounds read for the same line; the claim "not enough to hold" checked.
(3) §14 (2) of `where-safari-holds-the-asks.md` corrected in place, not dropped (model: disk-access.md §2).
(4) The new test claims rerun and each mutated (the six m4 mutants redone, plus surface_refusals's own).
(5) Diff 25768098a..703988b51: nothing outside the brief; m1-m6 each closed; design.md moved one clause only if §5.1's reading changed it.
(6) Scratch merge onto claude/safari-bitmap-handoff, line-doc size, comment budget; gate as far as the container allows.
Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-27 01:11 UTC: Recomputed: refusal, flush, unresponsive counts by grep match; §5.1 tables, m1, m5, m6 match rows; six m4 mutants caught; survivors: surface_refusals unresponsive=0, WebContent[ broadened, unsorted; ios flush-alone. Next: scratch merge, gate, findings, done.
2026-12-27 01:09 UTC: B1 counts recomputed by grep: match surface-refusals.txt (17 held 27.2 rounds all refused; STP 0; bitmap rounds 1-12 not held). Next: mutants (m4 six + surface_refusals), m6/m1 checks, scratch merge.
2026-12-27 01:08 UTC: claimed. Next: the brief.

## Result

Ready to merge: claude/safari-hold-whose-fault, 703988b51 (PR 1015, into claude/safari-bitmap-handoff); not merged (§Merges). Findings: docs/queue/SAFARI-HOLD-WITHOUT-OUR-CODE-FIX-REVIEW/findings.md.
B1 recomputed by hand (grep per kept log, measured): refused IOSurface, flush and unresponsive counts equal rows/surface-refusals*.txt in every round; 17 of 17 held Safari 27.2 rounds refused; Technology Preview 0 of 9; §17's bitmap rounds refused 1–12 and held 0 of 8. §5.1's two readings (theory) are given without choosing; the hand-off's rows hold no WebKit log, as said.
where-safari-holds-the-asks.md §14 (2) corrected in place and dated. m1, m2, m3, m5, m6 checked against the rows.
Mutants: the six of m4 now caught; 18 redone in all. Minors n1–n2 (no number moves): three surface_refusals mutants and the iOS flush-alone mutant survive; §4's "each mutant caught" is wider than the tests.
Scratch merge onto 4836f5ec9 clean; comment budget ok; line docs within 12 288 bytes; links as the base. Gate --quick --no-browser stops at prerequisites (WASM client not built); CI did not run on 703988b51.
Fixtures: GitHub's macOS VMs and virtual GPU, the committed kept logs (last 400 lines a round); no real Mac or iPhone.
In plain words: the fix counted correctly what the first review asked: on these test machines today's Safari is refused graphics memory in every run, and the preview build never is, so the preview's clean runs no longer read as proof of a fix. Our code is still not the cause. The tests now catch the mistakes the first review found; a few smaller untested corners remain, none changing a number.
Owner: the merge of PR 1015 into claude/safari-bitmap-handoff.
