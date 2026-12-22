state: done
started: 2026-12-22 06:14 UTC
heartbeat: 2026-12-22 06:21 UTC
by: Aip9xR5F
outputs: claude/work-ledger 3d182ea5c: docs/queue/HTJ2K-TRANSPORTS-RUN-REVIEW/findings.md; PR 603 not merged

## Plan

Decides: whether HTJ2K-TRANSPORTS-RUN's result on `claude/htj2k-transports` `1c5d953ea` stands (§Reviews, blind; nothing merged).
1. Page before rows: the protocol at `97962bda9` and the pilot amendment `19613eb90` both precede the first counted row's commit (`git log` order, the runner run's head sha).
2. Rows are what the page says: arms, forms, rounds, interleaving by seed, metrics, page commit cited in each row.
3. Recompute every number of §11 from `lab/htj2k-transports/rows/counted/` with my own script and `aa_rule.py --confirm --bar 0.05`.
4. Claim inside the fixtures: runners, Chrome version, no phone/radio named as limits; nothing quoted past saturation.
5. Each arm at its best: the jump finding (WT ×2-3 slower) checked against WT's driver/server path for an implementation loss.
6. The mutants of checks 1-5: read their runner logs; redo the cheapest where the container can.
Ends "ready to merge: branch, commit" or fix rows appended to the queue file. Findings in `docs/queue/HTJ2K-TRANSPORTS-RUN-REVIEW/findings.md`.

## Resume

2026-12-22 06:20 UTC: 2026-12-22 06:20 UTC: review done in scratch (recompute matches §11 exactly; page before run; Williams ok; mutants fire); B1: QUIC arms overflow the relay queue ~50% of packets at 150 ms, unreported. Next: findings.md + fix rows on the ledger, then done blocked-for-fix.
2026-12-22 06:14 UTC: claimed. Next: the brief.

## Result

1. **Reviewed, one blocker, not merged**: `claude/htj2k-transports` `1c5d953ea` (PR 603), `exact-frames-under-loss.md` §11; findings `docs/queue/HTJ2K-TRANSPORTS-RUN-REVIEW/findings.md`.
2. Holds: page `97962bda9` and its amendment `19613eb90` pushed before the one counted run (50978390648 at `c05f6be2d`, created 05:09:46); no counted run discarded; 2 000 rows, each cell 10 rounds, Williams-balanced, distinct seeds, every frame exact.
3. Recomputed with the reviewer's own code (`recompute.py` there): every stored metric, every §11 median and every verdict letter match exactly; check 2, cores, guard and failed visits too. Outcome C on every lossy form stands.
4. Mutants: the runner's logs show checks 1, 2, 4 firing; three more mutants of `checks.mjs` redone here, each fails a test.
5. **B1 (measured, from the rows)**: at 150 ms the QUIC arms (WT, WT′, H3, quinn `bbr`) have the relay's 100 ms queue drop about half the packets they offer (median 0.48-0.52, every visit, clean forms too); the TCP arms 0.02-0.03; at 40 ms the QUIC arms in 15-60 % of visits. §11 and `design.md` say nothing of it while attributing F, G and part of J to the transports under "one controller family".
6. Minor m1-m7: a few §11 ranges off (WS J to ×0.98, JF to ×0.94, H2 G misses 15 of 20), the jump's cause stated as fact (theory), a stale head and §10, a row name in the line doc, "WT fills fastest" (ties H3), the amendment's extra readings (change no verdict), forms run at once.
7. Gate: `check_links.py`'s 3 failures are the release's own; the rest of the gate not rerun here.
8. HTJ2K-TRANSPORTS-RUN-FIX (docs only, no rerun) and its review appended to the queue file.

**For the owner, in plain words:** the run's numbers are right and its verdict (no winner, nothing changes) stands. But the rows show something the write-up missed: on the long round trip, our server's sender pushes about twice what the link can carry, so the link's queue throws away about half of its packets, while the ordinary web servers lose about 3 %. So "every contender on the same kind of congestion control" did not hold in practice, and part of the gaps the page credits to the protocols may come from the two senders instead. The fix row adds this to the page. Whether our server's sender or the test link causes it is still open.
