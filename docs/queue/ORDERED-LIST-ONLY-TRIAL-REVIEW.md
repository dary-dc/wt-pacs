state: done
started: 2027-01-02 06:01 UTC
heartbeat: 2027-01-02 06:06 UTC
by: dz9gPGHv
outputs: ledger f01a409b37 findings and rows ORDERED-LIST-ONLY-TRIAL-FIX, -FIX-REVIEW; not merged, no PR

## Plan

Blind review (§Reviews, `queue-measure-2026-12-22.md`) of ORDERED-LIST-ONLY-TRIAL (by VCea7ALp; this session wrote none of it).
1. Order: the protocol commit `a15ccf7fea` (ledger) and the branch's protocol commit before the first counted row's commit, by git history.
2. Rows: the branch's raw rows match the page's arms, links, cells, seeded order, VOID rule; counts of visits and rounds.
3. Recompute: my own script (not the trial's `against_today.py`) over the raw rows, the paired intervals per link/cell/stop, T vs L6, T vs L2, L6 vs L2; compare with the page's §4 and Result figures.
4. Scope: every claim inside the fixtures (simulated links, synthetic series, one container, bbr-bound, no phone); the exact press "not measured" stated; predictions vs results explained.
5. Arms at their best: L2/L6 lab-levers build vs the reviewed branch; T as deployed.
Ends "holds" or fix rows (+ their reviews) appended to `queue-list-2026-12-30.md`; findings in `docs/queue/ORDERED-LIST-ONLY-TRIAL-REVIEW/findings.md`.

## Resume

2027-01-02 06:04 UTC: 06:25 recomputed the 1 800 rows with an own script (matches the page's figures, VOID counts); findings: c55 cause misattributed (extra whole frames land, measured), f140 SMALL L6 7/10 VOID, r40 JUMPS 1st loss unnamed. Next: findings.md, fix rows, done.
2027-01-02 06:01 UTC: claimed. Next: the brief.

## Result

**Done 2027-01-02: fix rows.** Blind review of ORDERED-LIST-ONLY-TRIAL; findings in `docs/queue/ORDERED-LIST-ONLY-TRIAL-REVIEW/findings.md` on the ledger (`f01a409b37`), with the reviewer's own recomputation (`recompute.py`, `landed.py` and their output). Not merged; no PR.
* Holds: protocol pushed before the pilot (`0c1eee5fb8`), the pilot's read before the first counted row (08:48:22 against 08:48:25); 1 800 rows as described; every figure, interval and verdict of §4 recomputed independently and matching; VOID as the page says.
* B1 (measured, from the rows' `landed`): the 0.17 s 6 MiB costs at c55 is one or two frames written for gestures already passed and delivered before the wanted one, about one frame's time each (2.15 MB at 103 Mbit/s); not BBR's start-up, as the page guesses. The same count stands beside f140's "not explained" jumps.
* B2: f140 SMALL's "6 MiB 0.61 s faster" rests on 2 pairs: L6 was VOID in 7 of 10 visits there. The host saturates there and nothing can be claimed.
* m1: an unnamed loss (r40 first jump, L6 against L2). m2: c55's JUMPS loss falls short of its pilot n (9 of 27). m3: c55's four losses listed in one place.
* Appended ORDERED-LIST-ONLY-TRIAL-FIX (page corrected in place, no new run) and its review; added the review to LIST-ONLY-W-DEFAULT's needs.
* Fixtures and limits are the trial's: simulated links through one relay, synthetic series, one 4-core container, bbr-bound, no phone.
* For the owner: the trial's main result stands. Lists only keeps today's gains. 6 MiB loses to 2 MiB beyond the spread at c55, so LIST-ONLY-W-DEFAULT changes nothing in W and leaves it to you. The rows now say why: a bigger window lets frames the reader has already scrolled past go out ahead of the one they want. That cost grows with W, which points to a W set from the link rather than one fixed size. That choice is yours.
