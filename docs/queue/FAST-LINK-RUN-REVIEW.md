state: started
started: 2026-12-23 00:31 UTC
heartbeat: 2026-12-23 00:41 UTC
by: i8J3fezp
outputs: (none yet)

## Plan

Blind review of FAST-LINK-RUN (PR 683, `claude/fast-link-run` 5ea67b6e7) by §Reviews, nothing on a host.
1. Page before rows: `fast-link.md` §4 at 5d04828ef predates every counted row; the counted run's commit 169db3816 cites it; diff §4 from there to the tip.
2. Rows are what §4 says: cells, rounds, seeded order, arms, frames; plan.json and run.mjs against §4.
3. Recompute §7's numbers (F ratios, floors, loss counts, receive cost) from `lab/fast-link/rows/` with my own script, not summary.py.
4. Claims inside fixtures (one runner type, headless, clean netem, dbts_b1 frames 0-15 and 40); P1's rule and the provisional reading.
5. Any arm below its best (windows, controller, H2 server, WS framing) against the design page.
6. Code: the gate's fast-link steps rerun, a few mutants redone, nothing outside the brief changed, simpler forms.
Ends "ready to merge: branch, commit" or fix rows (FAST-LINK-RUN-FIX, -FIX-REVIEW; TCP-CONTROLLERS and TRANSPORT-BY-LINK re-pointed).
Output: `docs/queue/FAST-LINK-RUN-REVIEW/findings.md` on this branch; nothing pushed to the reviewed branch.

## Resume

2026-12-23 00:41 UTC: rows recomputed (summary, aa inputs byte-identical); found: QUIC arms bimodal at 40 ms (~300 ms start delay), GSO skbs at the qdisc; next: findings.md, fix rows
2026-12-23 00:31 UTC: plan pushed; next: read fast-link.md at 5d04828ef and tip, recompute §7 from rows
2026-12-23 00:31 UTC: plan pushed; next: read fast-link.md at 5d04828ef and tip, recompute §7 from rows
2026-12-23 00:31 UTC: claimed. Next: the brief.

## Result
