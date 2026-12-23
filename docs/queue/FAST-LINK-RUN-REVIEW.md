state: done
started: 2026-12-23 00:31 UTC
heartbeat: 2026-12-23 00:44 UTC
by: i8J3fezp
outputs: claude/work-ledger, docs/queue/FAST-LINK-RUN-REVIEW/findings.md; reviewed PR 683 at 5ea67b6e7, not merged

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

Done 2026-12-23: PR 683 (`claude/fast-link-run` 5ea67b6e7) not ready to merge; three blockers, five minors: `docs/queue/FAST-LINK-RUN-REVIEW/findings.md`.
Holds: page 5d04828ef before every counted row; 400 rows in the seeded order (40 of 40 rounds recomputed); summary.md and summary/ regenerate byte for byte; checks 1-3 as stated; 5 of 6 mutants killed; workflow within the CI rules.
B1 (measured): the QUIC arms are bimodal at 40 ms, a ~300 ms later start in 5 of 10 visits at 1000·40 and 18 of 20 at 300·40; WT fast ×0.55 of WS, slow ×1.01 at 1000·40; the reported ×1.27 lead and "four-fifths" fit neither mode; two fast visits at 300·40 beat TCP while still dropping (284).
B2 (source): §2 models QUIC's initial window as 12 000 B; the arms' bbr starts at 240 000 B (quinn-proto 0.11.19; the server's own test), so every QUIC floor and P2/P3 prediction is off.
B3 (source, Linux v6.8): the qdiscs see GSO batches, not every packet; drops count batches, so "364 packets" is wrong in §7 and design.md.
P1 ruling: checks 1, 2 and the TCP arms at their floors clear the rig; the run counts as a measurement of the arms, once, after FIX restates it per mode.
Appended: FAST-LINK-RUN-FIX and its review (page and floors.py corrected, no new run), WT-START-MODE and its review (why the slow start); TCP-CONTROLLERS and TRANSPORT-BY-LINK now wait on FAST-LINK-RUN-FIX-REVIEW. Line doc: left to the fix row's branch (no push to the reviewed branch).
Limits: nothing run on a runner; netem/tbf absent from this container, so B3 is read from kernel source, not shown; the runner's kernel not recorded.
Owner: whether P1's rule is read as about the rig (this ruling: the run counts) or as written (the run is void, stage A again after WT-START-MODE).
