state: done
started: 2026-12-11 20:11 UTC
heartbeat: 2026-12-11 20:17 UTC
by: EUCrbDoX
outputs: this file and docs/queue/BBR-RATE-SAMPLE-REVIEW/ on claude/work-ledger (own scripts and their outputs, own mutants and the probe, the draft's quotes); reviewed claude/bbr-rate-sample 436801597; nothing pushed to it, no PR (none named); BBR-RATE-SAMPLE-FIX and -FIX-REVIEW appended to docs/queue-2026-12-09.md
## Resume
2026-12-11 20:20 UTC: done. Nothing to resume.
2026-12-11 20:14 UTC: the patch read against quinn-proto 0.11.19 (checksummed crate) and the draft; the 9 crate tests pass; verdict re-derived by an own script (39 readings equal, blown counts and Fisher p equal); every blown visit's readings listed.
## Result

Blind review of BBR-RATE-SAMPLE (`claude/bbr-rate-sample` 436801597). **One blocker (B1), on what the headline claim covers,
not on the numbers or the verdict.** Every measured number re-derived equal; the verdict "not the sample fix to carry as it
stands; it ends the blow-ups" stands. Fix loop appended: BBR-RATE-SAMPLE-FIX, BBR-RATE-SAMPLE-FIX-REVIEW.

1. **Rows re-derived** (`time_mine.py`, `blown_mine.py`, own code, own bootstrap): 300 visits, 10 void, 0 errors; all 39 AR
   readings fall the same way (11 cost, 18 tie, 10 help); blown counts and Fisher p equal (LOSS 0/20 vs 16/40 p 0.0004; JIT
   1/20 vs 38/40). The first-picture cost is in every round of every LOSS and DEEP18 cell (AR − AB +27 to +336 ms).
2. **Readings against each blown visit** (`blown-out.txt`): every blown AB or AA visit had its estimate ≥ 2.1× the link;
   some calm ones were over 2× too (DEEP18 up to 9.7×, its 800 ms FIFO absorbing it). AR's one blown visit (JIT K, round 4,
   1.24 MB) is **void** and its estimate peaked at 1.11×: that loss is not from an over-reading (m2).
3. **The patch against the draft and quinn** (`draft-quotes.txt`): every quote verbatim; quinn's `time_sent` and `on_sent`'s
   `now` are the same instant (`packet_builder.rs` 229, `connection/mod.rs` 937), so the lookup holds. One departure is
   unnamed (B1). 9 crate tests pass; own mutants: 5 killed, 2 survive (m1), 2 equivalent (`mutants-mine.txt`).

## Findings

* **B1 (blocker): the measured cost is stated as the draft's estimator's, but the patch departs from the draft exactly where
  the cost sits.** `end_acks` drops every send state up to and including the newest acked one (`s.sent_time <= p.sent_time`),
  and sends at one instant share one state. So when a later ACK frame acks more packets from a send instant an earlier frame
  already sampled, the lookup fails and that frame makes **no sample**. The draft makes one on every ACK that newly acks a
  packet, and drops a packet's state only when that packet is acked (`P.delivered_time = 0`). The probe shows it: two sends at
  one instant, acked in two frames, give 60 000 B/s then nothing; with `<` the second frame reads 60 000 B/s (**measured**,
  the crate). *Theory*: in a connection's first round (bursts of up to 24 GSO segments a send), most of a burst's ACK frames give no
  sample, and those are the ones whose `delivered` grows toward the true rate. That can hold AR's estimate low early
  (0.66× at 250 ms) and slow the start, a second candidate cause of the 6-11 % first-picture and exact-frame cost beside §9's
  theory. §9 lists three departures and not this one. The line doc says "the sample made as the delivery-rate draft specifies
  … costs the first picture", and the status file's owner paragraph says "because the release's early over-guess happened to
  give a fresh connection a bigger first burst" as a fact, where §9 itself says theory, not checked by intervention. The fix:
  name the departure, scope the claim to the patch, label the cause, then the check by intervention (AR2 with `<`, its test
  adjusted) on the start cells. The fix row's brief has it.
* **M1 (major): the status file's Result item 4 says AR is "within 10 % on LOSS and JIT" beside C.** JIT J1's jump is AR 1.13×
  C (`verdict-rate-1211.txt`). §9 states the exception correctly. Correct the status file in place.
* **m1: two lines of the patch are untested.** Mutant R3 (`in_flight` not synced to quinn's at `end_acks`, so no reset after a
  loss) and R7 (app-limited dropped on the delivery path) both pass all 9 tests. Add a test each, or name them as untested.
* **m2: AR's one blown visit is void and had no over-reading.** The 1 MB bar sits at JIT's floor: R and C lose 0.95-1.04 MB in
  most JIT visits, so their 6/20 and 4/20 blown are near-threshold counts. Say both beside the JIT counts in §9.
* **m3: the run's limit "the patch's departures from the draft" points at a list that misses B1's.** It closes with B1.
* **n1:** the draft picks the newest packet by `P.delivered` with a strict `>`, which as written makes no sample from the first
  flight (all `P.delivered` = 0). The patch picks by send time, as Linux does. It is harmless, but it is a departure: name it.

**Fixtures and limits of this review**: the branch's 300 rows as committed (`dbts_b1-q8-g8` with `dbts_b1`, one DBT volume; the
userspace relay's LOSS, DEEP18, JIT on one 4-vCPU container, headless Chromium, software decode; 5 rounds, 4-5 kept visits a
reading). Nothing was re-run in the browser. The probe and the mutants ran in the patched crate alone, not in a connection.
How often B1's case arises in the run, and whether it moves the first picture, is **not measured**. The fix row measures it.
Owner decision: none.

**For the owner, in plain words**: the run's numbers are right. I recomputed every one of them from the raw rows with my own
code and got the same answers. The new speed reading never ran above 1.15× the link, and the floods of lost data stopped.
But the patch is not exactly the method it was built to copy. quinn sends packets in bunches stamped with one time. When the
acknowledgements for one bunch come back spread over several messages, the patch takes a reading from the first message and
then ignores the rest. The method it copies takes a reading from every message, and the later ones are the readings that show
the link's full speed. So in a connection's first moments the patch may be reading the link as slower than it is. That would
explain the 0.1 s it costs the first picture, as well as the run's own explanation does. Until that is tested, "the correct
measurement costs the first picture" is not shown. Only "this patch costs it" is. The fix row changes one comparison in the
patch so it stops ignoring those messages, and times the first picture again. If the cost goes away, the fix is ready for a
host run. If it stays, the run's explanation gains weight.
