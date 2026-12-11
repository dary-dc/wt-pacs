state: done
started: 2026-12-11 14:00 UTC
heartbeat: 2026-12-11 14:07 UTC
by: mQArEYgY
outputs: claude/bbr-cost 41b3639fb (docs/transport/bbr-cost.md; docs/lines/transport.md, a dated correction: bbr the default), from claude/release-v0; docs/queue/BBR-COST/ (wire.py, visits.py, wire-levers.txt, loss-visits-levers.txt) on claude/work-ledger; no PR (none named), nothing merged
## Resume
2026-12-11 14:07 UTC: done. Page pushed on claude/bbr-cost 41b3639fb; check_links.py 0 unresolved, check_personal_paths ok; no code changed, so no other gate step applies.
2026-12-11 14:04 UTC: found the prior reading (claude/release-v0 docs/transport/transport-conclusions.md §1: quinn's BBR against BBRv3, bbr-bound measured, the ways out ranked); RANKED-ADOPT's LOSS: 7 of 20 visits of the release lost > 1 MB. Writing docs/transport/bbr-cost.md on claude/bbr-cost (from claude/release-v0) and the rows' re-read under docs/queue/BBR-COST/.
2026-12-11 14:02 UTC: read quinn-proto 0.11.19's BBR and pacer, RANKED-LEVERS' rows (the LOSS loss is relay overflow, bimodal: 12 of 30 BBR visits), the BBRv3 draft-ietf-ccwg-bbr-04, s2n-quic-core 0.92.0's BBR, Scholz et al. 2018. Next: the release's wiring and the host profiles, then the page on claude/bbr-cost. Nothing pushed on a line branch yet.
2026-12-11 14:00 UTC: claimed (due.py listed it; needs none; H2-ARM-RUN running with a fresh heartbeat, the earlier rows' needs
unmet). Next: read quinn's BBR at the version the release pins, RANKED-LEVERS, RANKED-ADOPT and LINK-CEILING's rows; write
the page on `claude/bbr-cost` from `claude/release-v0`. Nothing runs on the host (theory first, nothing run).
## Result
1. **The cost (measured, re-read)**: on the relay's LOSS form, 7 of 15 `bbr` visits an arm (RANKED-LEVERS AB, PB) and 7 of 20
   of today's release (RANKED-ADOPT) lose 4-20 MB; `cubic-restart` 0 of 30. The loss is the 200-packet queue's overflow
   (2 822-12 079 packets), not the link's random loss; all or nothing per visit (window 327-493 kB calm, 0.85-3.7 MB blown);
   blown visits are slower too (J1 fill 4.0-5.2 s against 3.3-3.4).
2. **Why (source, then theory)**: quinn 0.11.19's bandwidth filter is only offered higher samples, so one per-ack sample above
   the link sets the estimate for the connection; the window is 2 x it x min RTT; loss never shrinks it; the pacer ignores
   BBR's rate. Not checked by intervention: no row logged the estimate (`metrics().pacing_rate` makes it loggable).
3. **Neighbour (source + measured earlier)**: Scholz et al. 2018 verbatim; quinn's BBR took 98.8 % against kernel TCP behind a
   shallow FIFO, 49.9 % behind fq_codel. **Phone plan cost**: unknown, no carrier text read.
4. **Options**: ten, none ruled out without theory; measured ones (ranked under cubic: x1.9-2.9 fill; `bbr-bound`: up to x8.3)
   cost time. **Recommended to measure first**: a rate cap over quinn's BBR from `loss_bound.rs`'s per-round delivery rates
   (~40-60 lines, no quinn patch); the upstream form is quinn's filter fixed. The policer profile is predicted to defeat it.
5. **Plan**: check 1 by intervention (the estimate logged, the cap on and off), then the host's five profiles with a TCP
   neighbour; rule to be committed by the row that runs it.
6. **Fixtures and limits**: `dbts_b1-q8-g8` / `dbts_b1` only; relay rows on one 4-vCPU container, software decode, 5 rounds;
   nothing run on the host or a phone; PHONE-ROUND-SITTING-RANKED's bytes not in yet.
7. **Owner**: none needed now; the rate cap's build and its measuring row are the next rows to queue.

*For the owner, in plain words*: BBR estimates how fast your link is and keeps twice that much data in flight. quinn's version
only ever raises its estimate, and it judges speed from two packets at a time, so one lucky pair of acknowledgements can
convince it the link is five to twenty times faster than it is. From then on, in that session, it pushes data the network
must throw away: on the simulated lossy link about half the sessions lost 4 to 20 MB, and were slower, not faster. Loss does
not slow it down, which is also why it crowds out other traffic on a shallow queue. The cheapest fix keeps BBR's good side
(it shrugs off random radio loss) and caps its window by what the link actually delivered in the last ten round trips; the
server already measures that. It is a theory until a run logs the estimate and switches the cap on and off.

*Corrected 2026-12-11, BBR-COST-FIX (by `docs/queue/BBR-COST-REVIEW.md` §Findings; the text above kept)*: item 1's window
ranges are AB's and PB's; a visit is classed by bytes lost or overflow, not its end window (M1). Item 2's "loss never shrinks
it": loss holds the effective window to what is in flight through quinn's recovery window; it never shrinks `cwnd` or the
estimate (m1). Item 4's recommendation is withdrawn: the rate cap is the bound built and retired in October
(`transport-conclusions.md` §1 *A bounded BBR, retired*: kept BBR's fill on loss, collapsed on ±20 ms jitter, 79.9 s), and
on LOSS it binds every calm visit (B1); the ranking is now provisional: quinn's filter fixed, then a Cubic that skips the cut
on a loss classed random, then the cap at g = 2 only beside a jitter cell. In the plain words, "Loss does not slow it down"
reads "loss holds it back only until a round passes without loss", and "the cheapest fix" is the one already tried and
retired. `claude/bbr-cost` `cfe3acf7a`.
