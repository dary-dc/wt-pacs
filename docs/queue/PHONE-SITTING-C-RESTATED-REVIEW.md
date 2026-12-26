state: done
started: 2026-12-26 04:46 UTC
heartbeat: 2026-12-26 04:50 UTC
by: 1V3XC7JG
outputs: docs/queue/PHONE-SITTING-C-RESTATED-REVIEW/findings.md on claude/work-ledger 3eb347442; fix row appended; no PR

## Plan

Decides: whether `docs/queue/PHONE-SITTING-C.md` (ledger `ce199fb37`) holds as sitting C's pre-registration; blind (wrote none of it, nor its decision).
Checks, each against its source, simplest first: (1) the brief's asks present (three facts, ≤ 75 min, data budget, arms, order, image per arm and whether it exists, voids, outcomes; no time, port or device named; plain prose);
(2) every sourced figure at its page: the three facts and P1–P3 sources in `links-and-needs.md` (PR 950), the decision §7 and its review, the old §Sitting C's 90 min and 3.5 GB, sent-bytes §9's 29 %, the 11-11 89/89;
(3) the code claims: q* and the candidate's only difference in `bounded_classify.rs` (`claude/controller-candidate`), `rtt_latest_us` in the loss trace and its absence from the CC row at B13's commit, `on_ack`/`on_end_acks` in the wrapper, `losses.py`'s rule, `viewer_cells.py`'s flags and cell C/S arms, `--most-mb`;
(4) minutes, MB and the 13.9 → 11.8 GB recomputed; (5) the reversal of §7 (one arm) judged: does fact 1's count size the candidate's gain, or is an arm below its best.
Ends "ready to merge: none (ledger docs)" or the fix row and its review appended. Nothing run, no phone, no host.

## Resume

2026-12-26 04:47 UTC: Plan pushed. Next: check sources (decision §7, links-and-needs, bounded_classify.rs, cc_trace.rs at B13, viewer_cells.py), recompute figures
2026-12-26 04:46 UTC: claimed. Next: the brief.

## Result

Done 2026-12-26, blind review of `docs/queue/PHONE-SITTING-C.md` at `ce199fb37`: two blockers, five minors (`docs/queue/PHONE-SITTING-C-RESTATED-REVIEW/findings.md`, ledger `3eb347442`). Nothing run; no phone, no host.
Holds: the brief's asks, the sources as quoted (links-and-needs §Only a measurement, P2's round trips, the old §Sitting C's figures), the minutes and MB recomputed (1.42 GB; 13.9 → 11.8 GB), `viewer_cells.py`'s flags, B13's trace fields, and the reversal of §7 to `cubic-restart` alone (K3 not run, no image carries the candidate).
B1: the candidate's rule is stated without its 2 % round bound, its persistent-congestion cut and q*'s 16 ms ceiling (`bounded_classify.rs` `d003f2b47`; `losses.py` lacks the ceiling too), so fact 1's share is an upper bound, not "exact".
B2: fact 3's app-limited samples are the frame's last packets, which crossed the frame's own queue; P3 would be met by that queue and cannot be refuted by the noise it names.
Minors: B13 already gives the buffer half of fact 2; the B13 fallback's read opens unstated; the short-sitting page's old C row, total and owner item 6 not updated; "per-ack" is per batch; loss per round from 250 ms rows labelled.
Appended: PHONE-SITTING-C-RESTATED-FIX and its review; SITTING-C-TOOLS-REVIEW now also needs the fix (its reader follows the page word for word). Ready to merge: none (ledger docs, no branch).
For the owner: the restated phone test is sound in shape and in its arithmetic: about an hour, about 1.4 GB, Cubic alone. Two of its readings need tightening before anything is built for them. The count of losses the newer rule would have ignored overstates it a little, because that rule still reacts once a round loses more than 2 %. And the "delay when the viewer is barely asking" would really measure the delay the viewer's own last picture caused, not the network's noise. Both are fixed on paper by the row now queued. No decision is asked of you.
