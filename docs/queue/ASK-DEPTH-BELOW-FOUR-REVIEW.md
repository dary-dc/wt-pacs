state: done
started: 2026-12-25 07:32 UTC
heartbeat: 2026-12-25 07:37 UTC
by: K1Dv5WWt
outputs: none: findings and fix row on claude/work-ledger d0b222bfe; PR 874 not ready

## Resume

2026-12-25 07:35 UTC: 07:45 UTC: pre-registration pushed 05:39:51 before the first row 05:40:00; medians recomputed, all match; mutant (4) redone, fails 2 tests; floor 1 passes every test; r150 SCROLL-JUMP 0.857 and SCROLL 1.087 per round cross their bars (one of four each). Next: gate, findings, fix row
2026-12-25 07:32 UTC: claimed. Next: the brief.

## Result

Done 2026-12-25, not ready to merge: blocker B1; fix row ASK-DEPTH-BELOW-FOUR-FIX and its review appended (ledger d0b222bfe). Findings: `docs/queue/ASK-DEPTH-BELOW-FOUR-REVIEW/findings.md`.
Read: `claude/ask-depth-below-four` 1883b4de6 (PR 874, into `claude/ask-depth-by-link` db6ba13f3, contained); rig da8d4410e; ledger cce1c408a.
Held: the page b2ea2007e pushed 05:39:51Z, before the first counted row (05:40:00Z); every median, slowest step, x taken and depth recomputed from the 96 rows equals the page's; the mutant redone (ASK_FLOOR 4: 2 tests fail); the correction to WANTED-LIST-IN-PRODUCT's Result made in place; nothing outside the brief, one constant.
B1: F2 is admitted on two margins four rounds do not settle (measured per round; derived: resampled 95 % interval). r150 SCROLL-JUMP F2/F4 0.857 against the 0.90 bar: one round of four 0.916, interval 0.64–0.93, the median leaning on one F4 visit of 5 526 ms. r150 SCROLL 1.087 against the 1.10 rule-out: one round 1.120, interval 1.06–1.11. Settled for contrast: r40 SCROLL-JUMP 0.59–0.75.
m1: ASK_FLOOR 1 passes every test (the test's link gives 2 by the formula itself). m2: the floor applies after 4 gaps, the brief said 8; not stated as a departure.
Fixtures: the row's own (16×16 HTJ2K stand-ins at 2.08–2.20 MB, relay at 20 Mbit/s with a 170-packet queue overrunning on r150, headless Chromium, 4-core container); no time is a phone's.
Gate: stops at its prerequisites here (no wasm-pack); comment budget, line-doc size (client.md at 12 288), links and downloader tests run by hand, green. CI did not run on PR 874. No line doc changed: a review pushes no output branch.
For the owner: the change asks for 2 large images at a time instead of 4 once the link is timed. On the shorter link it clearly helps a jump after scrolling (about a third faster). On the slower link, the gain that decided it (14 %) and the cost that could have ruled it out (a scroll 9 % slower in sum) both sit so close to their limits that four runs cannot tell which side they fall on. A fix row reruns only those two cases, more times, with the rule for "settled" written down first; if they stay unsettled the depth stays at 4.
