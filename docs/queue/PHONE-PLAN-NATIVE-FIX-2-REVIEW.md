state: done
started: 2026-12-24 21:24 UTC
heartbeat: 2026-12-24 21:31 UTC
by: Hooiyphv
outputs: claude/work-ledger, docs/queue/PHONE-PLAN-NATIVE-FIX-2-REVIEW/findings.md; PHONE-SWITCH-FRAMES-OWED amended

## Plan

Decided: whether the page's B1 (ledger `7fff86a9f`) names one design, and whether that design can count a *nearby* round
with the window arrived at the loss. Read: the fix review's findings, the page's diff, cell O's page and code
(`claude/phone-switch-frames-owed` `f72fc0a72`: `frames-owed-at-a-network-loss.md` §2-4, `lab/phone/viewer_cells.py`
`void`, the client's `linkOwed`/`linkFrames`), cell S's rows. Checked by: each void rule against the code; its constants
recomputed from the rows; the page's seven points and totals recomputed. Outcomes: a blocker in cell O goes to its
running row as a dated amendment (the 20:55 precedent) and to its review; one on the page appends its fix row and review.

## Resume

2026-12-24 21:30 UTC: Findings and the PHONE-SWITCH-FRAMES-OWED amendment pushed at ledger 09c10701c. Next: ledger.py done.
2026-12-24 21:24 UTC: claimed. Next: the brief.

## Result

Blind review of `docs/queue/PHONE-PLAN-NATIVE/page.md` §B1 at ledger `7fff86a9f`: `docs/queue/PHONE-PLAN-NATIVE-FIX-2-REVIEW/findings.md`.
One design: yes, B1 names cell O (`frames-owed-at-a-network-loss.md` at `dd95330fa`, or the commit its review accepts) and adds no rule.
Can it count a round with the window arrived at the loss: yes, B1 (cell O's): rule 5's 44.2 Mbit/s is the window over the dial-to-decoded `fillMs`, while the link's per-frame rate in cell S's rows averages up to 48.0 Mbit/s (4 of 9 opens above it, *derived*), and its 0.31 s is one switch under battery saver; both err toward valid, at the margin (the read falls about 0.1–0.25 s after the first picture, *derived*).
M1: the page's *pays* leads to the browser's recovery, which cell O (one read, before the loss) does not give; cell O meets none of its row's 20:55 amendment.
Action: PHONE-SWITCH-FRAMES-OWED amended (dated 21:30, before any counted run): rule 5 takes the round's own loss from the phone's events and a rate that bounds the link from above; its review holds it as a blocker if unmet. No fix row for the page.
m1: the opening window is 16 frames (two groups of 8; `openingWant` at `f72fc0a72`), not 10 (the report's end-of-walk window), so the page's point 5 is wrong on it. m2: point 1 checked, the command comes about 45–134 ms after the first picture. m3: on demand's command is coded at frame 8's step, not 0.5 s before.
Totals hold (A, B, C 565–605 min; GB unchanged). No line doc changed: no output branch.

For the owner: the plan points at one test design now, but that test can still count a round where nothing was left to arrive: it assumes a top download speed and a Wi-Fi drop delay that the phone's own records beat or that came from one unusual switch. The fix goes to the test being built, before any run, and the plan is ready once that test's review accepts it.
