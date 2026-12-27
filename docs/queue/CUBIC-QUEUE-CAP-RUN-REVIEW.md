state: done
started: 2026-12-27 05:03 UTC
heartbeat: 2026-12-27 05:09 UTC
by: iZyaHfsa
outputs: claude/work-ledger e9c62d2fb (findings, fix rows); claude/cubic-queue-cap 38ae50411 (line doc); PR 1045 reviewed, not merged

## Resume

2026-12-27 05:07 UTC: 05:25 UTC: verdicts recomputed from the raw rows by the reviewer's own script (scratch); all P1–P5 numbers reproduce; findings drafted: let-gos on K1, R1I, R2I unreported, K1 misses at 1.27–1.30x with no bottleneck queue. Next: findings.md in docs/queue/CUBIC-QUEUE-CAP-RUN-REVIEW/, fix row + review appended, line doc, done.
2026-12-27 05:03 UTC: claimed. Next: the brief.

## Result

Blind review of the BDP cap's run (`docs/transport/evidence/cubic-queue-cap.md` §The run, `claude/cubic-queue-cap` at `f9521e4d3`) against its protocol at `6e77c52df` (pushed 01:39, first counted visit 02:28).
(1) Every verdict recomputed from the raw rows by the reviewer's own `docs/queue/CUBIC-QUEUE-CAP-RUN-REVIEW/recompute.py`: all figures reproduce. The retirement stands: P2 refuted for both arms on NB500 in every round (-10.9 to -20.5 points).
(2) The alarm's (g + 1) x departure changes neither P1's nor P2's verdict: at g = 2 it is the page's rule, and Q2 alone refutes both.
(3) The range rule read one-sided for gains and as the floor alone where C sits at the link's rate; slower in every round is a cost as written (R2I, ~1 %, Q3's fill unreported).
(4) Blocker B1: let-gos the page leaves out - K1 (constant link, no bottleneck queue) 6/8 and 8/8, misses at 1.27-1.30 x a 26.4 ms least; R2I 8/8 at 16.5 s, at the idle promotion after the pause; R1I 8/8. The Verdict's "misreads the queue when the link's rate falls" is one cause of three.
(5) Fixtures, saturation and scope named and kept. Minors m1-m4 in findings.md.
Not ready to merge: fix row CUBIC-QUEUE-CAP-RUN-FIX (doc only) and its review appended; a note added to CUBIC-QUEUE-CAP-REWORK's brief. Gate not run (one line-doc line changed; its size step checked on the merged tree: 12 288 bytes).
For the owner: the run was done as planned and its numbers check out; the fix stays dropped. But its self-check also switched itself off on a steady line with no queue and right after a quiet spell, when the phone's radio wakes up - not only when the line slowed. The page is corrected by a short row, and the redesign must answer all three.
