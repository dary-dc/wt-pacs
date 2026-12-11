state: done
started: 2026-12-11 14:14 UTC
heartbeat: 2026-12-11 14:18 UTC
by: YcMTKQPr
outputs: claude/bbr-cost cfe3acf7a (docs/transport/bbr-cost.md and docs/lines/transport.md corrected in place); docs/queue/BBR-COST.md's Result, a dated correction line
## Resume
2026-12-11 14:18 UTC: done. No code changed, so the gate's other steps do not apply (check_links 0 unresolved, check_personal_paths ok on cfe3acf7a). Nothing run.
2026-12-11 14:18 UTC: page corrected and pushed (cfe3acf7a); BBR-COST's Result given a dated correction. check_links 0 unresolved, check_personal_paths ok. Next: Result, DONE.log.
2026-12-11 14:14 UTC: claimed (due.py listed it; needs none; H2-ARM-RUN running, heartbeat 13:55; TCP-IDLE-CHECK and PHONE-ROUND-SITTING-RANKED local, not done). Next: read BBR-COST-REVIEW's findings and claude/bbr-cost, correct docs/transport/bbr-cost.md in place.
## Result
1. **B1**: `docs/transport/bbr-cost.md` §3 now names option 2 as `transport-conclusions.md` §1 *A bounded BBR, retired*
   (g = 1.25 there): kept BBR's fill on 1 / 3 % loss with 0 % overflow, collapsed on ±20 ms jitter (79.9 s, 4 of 7 on the
   floor), retired 2026-10-02, its cause quoted. What g = 2 changes (theory): the shrink needs srtt above 2 × min instead of
   1.25 ×; stable where the delay is the connection's own queue; narrowed, not removed. "By construction" corrected: ≈ 200 kB
   on LOSS (derived) binds every calm visit (327-567 kB), cutting quinn's `max_ack_height` term; its time unmeasured.
2. **Re-ranked, provisional** (theory): quinn's filter fixed (option 3), then a Cubic that skips the cut on a loss classed
   random (new row 10), then the cap at g = 2 only beside a jitter cell. The plan gains the ±20 ms jitter cell (relay; no host
   profile has jitter) and calm-cell time under any cap.
3. **M1**: visits classed by bytes lost or overflow (4.2-19.8 MB / 2 822-14 945 against 0.06-0.28 MB / 0-161); window
   ranges said AB's and PB's. **M2**: row 10 added; AWB (3 of 15 blown, 5.35-15.93 MB) row 11 and in §1, its counters'
   disagreement named; the window gain named with its theory. m1-m4, n1 (draft-06 checked, verbatim), n2 (line doc) fixed.
4. Each a dated correction line, the old text kept; BBR-COST's Result corrected the same way.
5. **Fixtures and limits**: as BBR-COST's: `dbts_b1-q8-g8` / `dbts_b1`, relay forms on one 4-vCPU container, software
   decode, 5 rounds (RANKED-LEVERS), 20 visits an arm (ADOPT). Nothing run on the host or a phone; quinn-proto 0.11.19 and
   draft-06 fetched 2026-12-11.
6. **Owner**: nothing now; BBR-COST-FIX-REVIEW is next.

*For the owner, in plain words*: the page now says plainly that the fix it recommended was tried in October. It held up on
lossy links but fell apart when the delay jittered, which phone links do. It also says that the cap would trim healthy
sessions too, not leave them alone as the page had claimed. So the recommendation is now provisional and the order has
changed. First comes repairing quinn's estimate so a bad reading wears off after a few round trips. Second is a Cubic that
ignores losses that look random. The old cap comes last, and only if it is tested under jitter. The diagnosis and the cost
figures did not change.
