state: done
started: 2026-12-26 11:41 UTC
heartbeat: 2026-12-26 11:48 UTC
by: Y6pB8ng4
outputs: docs/queue/LIST-BOUNDED-TRIAL-REVIEW/findings.md on claude/work-ledger; fix rows appended; not merged

## Plan

Blind (by: pvQt9vJx wrote the trial), §Reviews, against `claude/list-bounded` 359e7e706 (PR 891), not merged.
1. Page before rows: the commit of `docs/design/evidence/list-with-a-bound.md` §5 (and its amendment for R, LR) against the
   first counted row's commit, set by set.
2. Rows what the page says: counts per arm, cell, link, round; voids and left-out visits named.
3. Recompute §8/§9's table and deciding ratios from the raw rows with a script of my own, not `bounded.py`; then diff
   against `bounded.py`'s output.
4. The test page's code (`lab/want-message/`, page keys, downloader): any cost charged to one arm only.
5. Claims inside the fixtures (one container, userspace relay, no loss, padded frames); any arm below its best.
6. Code: rerun the lab levers' unit tests, redo two mutants; nothing outside the brief changed.
Ends "ready to merge: branch, commit" or fix rows (a blocker appends FIX and FIX-REVIEW).

## Resume

2026-12-26 11:47 UTC: 12:50 findings written (B1 the rig's lab-levers load by key; M1 B is A4+bound; M2 frame-session product path; m1-m3); next: append LIST-BOUNDED-TRIAL-FIX and its review, LIST-GESTURES-TRIAL's need, push, done.
2026-12-26 11:44 UTC: 12:25 steps 1-5 read: page before rows (yes), table and ratios recomputed by my own script (match), one cost found charged by key (the lab levers' load: every arm without a page key has the earlier first picture, 3 sets), B built as A4+bound not A*+bound, x on SMALL misstated. Next: lab levers' tests rerun and two mutants (server, cargo test --features lab-levers), then findings.md.
2026-12-26 11:41 UTC: claimed. Next: the brief.

## Result

LIST-BOUNDED-TRIAL-REVIEW done 2026-12-26: blind, `claude/list-bounded` 359e7e706 (PR 891), not merged; findings in docs/queue/LIST-BOUNDED-TRIAL-REVIEW/findings.md.
Holds: §5 and its amendment pushed before every counted set; every median of §9's table and the recheck recomputed to the ms by an independent script; the deciding ratios and intervals reproduce (r150 JUMP L ÷ A*-bound 0.950, 0.708–1.409); second dials 11/62, 4/36, 8/36, 0/160 as stated; lab levers' tests green, four mutants redone and killed. The verdict (L refuted, outcome 1) stands.
B1 (measured): the rig loads the page's lab levers only for arms with a key (run.mjs, head.js imports lab/viewer/levers.js before the metadata, through the relay), so every keyed arm's first picture is ~6 RTTs later; in all three sets the arms without a key (A839, B) are the early ones. §8's and §9's "not explained" first pictures are the rig, and the owner's paragraph wrongly credits the bound with a sooner first picture.
M1: B ran as A4 + the bound, not the pre-registered A + 839 (A*-bound) + the bound; against A*-bound B is 1.59x on r150 BURST, 0.83x on r40; §9 does not name it. M2: frame-session.ts changes the product's stream-cut path outside any lab key (theory: a fill frame cut after its head is never failed at close). m1-m3: rows' R/LR labels, x on SMALL misstated (A4 1.07-1.08), the Result's fill ratio against an arm below its best.
Appended LIST-BOUNDED-TRIAL-FIX (one line in run.mjs, a check run, §§8-9 corrected; M2 gated on the lab handler, tested) and its review; LIST-GESTURES-TRIAL now needs the fix review. Fixtures: one 4-core container, userspace relay 20 Mbit/s, no loss, padded frames; no time is a phone's. No line doc touched: no output branch of this row.
In plain words for the owner: the trial's numbers are right and its verdict follows its own rule. One thing it told you is wrong: the leash did not make the first picture come sooner; the test page simply loaded its test settings for some ways of asking and not others, which costs a few round trips. That gets fixed and corrected before the next race on the same rig.
