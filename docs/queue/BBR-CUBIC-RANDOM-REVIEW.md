state: done
started: 2026-12-11 17:31 UTC
heartbeat: 2026-12-11 17:36 UTC
by: djDXzVHV
outputs: this file and docs/queue/BBR-CUBIC-RANDOM-REVIEW/ on claude/work-ledger (own scripts, their outputs, the quinn-proto quotes, the surviving mutant); reviewed claude/bbr-cubic-random 9f530ee2d; nothing pushed to it, no PR (none named)

## Result

Blind review of BBR-CUBIC-RANDOM (`claude/bbr-cubic-random` 9f530ee2d, from `claude/bbr-cost` a22d0bf4a, which contains
`cfe3acf7a`). **No blocker. The verdict stands: worth a host or phone run; nothing adopted.** One major and two minors, none
of which moves a number in the verdict.

1. **The rule came first** (*measured*, git): `4b6ff239f` (16:36:17 UTC) holds the rule; the step-1 rows were committed at
   16:45 (`e108595a6`), the first arm visit is stamped 16:55:22 and the last 17:18:37; `git diff 4b6ff239f 9f530ee2d` on
   `bbr-cost.md` only appends below the rule, so not a word of the rule changed after the rows.
2. **Step 1 re-derived** (`cls_mine.py`, `cls-out.txt`). My own script takes truth from the relay's drop log (the first
   drop at or after each event's `sent_ns`, within 5 ms or 2 ms, same result), opening events by QUIC's recovery rule, and
   the verdict at q\* = max(4 ms, min RTT / 8). It matches `classifier-1211.txt` on every cell: C→R 0 of 18, 18, 22, 21,
   2, 8; R→C on `loss` 46 of 284 (16 %) under `cubic-classify` and 13 of 120 (11 %) under `cubic-restart`. No event went
   unmatched. Prediction 3 failed as the row says.
3. **Step 3 re-derived** (`arms_mine.py`, `arms-out.txt`, 180 visits, no error, no `VOID`, my own bootstrap with 5 000
   draws and a different seed). Every median ratio, interval and loss in the table matches to the second decimal. The
   intervals differ by at most 0.01 (LOSS K C÷R [0.29–0.49] against [0.30–0.49]). The C skips match: 218 of 329 on LOSS,
   20 of 20 visits, 0 of 50 on DEEP18, 0 of 60 on JIT20, R 0. **The rule's terms all hold.** By `fillMs` rather than
   `refillMs`, K gives C÷R 0.34 [0.32–0.67], still within the rule.
4. **The crate against quinn-proto 0.11.19** (`quinn-sources.txt`). All ten methods of `Controller` are forwarded. quinn
   reports an ECN CE mark as `on_congestion_event(now, largest_sent_time, false, 0)`, which the wrapper always cuts, as its
   comment says. The skip returns before Cubic, so Cubic's `recovery_start_time` stays unchanged.
5. **The mutants**: `mutants.sh` re-run, unmutated pass and all six killed, as `mutants-1211.txt` says.
6. **The skip seen per event** (`skip-vs-window.txt`): in 764 of 765 opening events of `cubic-classify`, the window held
   exactly when the trace's `rtt_latest` classed the loss random. That covers 325 of 326 in step 1 and 439 of 439 in the
   arms. So the measured binary decided as the rule's recomputation assumes.

**Findings**

* **M1 (major, the test, not the verdict; pre-existing code)**: no test drives `on_ack`. Deleting `self.note_ack(now, sent,
  rtt.min());` from `LossClassify::on_ack` leaves a wrapper that never skips in a real connection, because
  `min_rtt` stays zero. That mutant **survives** the crate's 7 tests and the server's 2 flag tests
  (`mutant-on-ack.txt`, *measured*). So does dropping the `inner.on_ack` forward: no test calls `on_ack`. The result's
  "all six mutations ... fail the crate's tests" is true of its list, but the list leaves out the seam that feeds the
  classifier. These runs are not affected: item 6 and firm checks (b) and (c) show the seam working in the measured binary.
  Before any adoption, add a test through quinn's real path (for example a loopback connection, since `RttEstimator` cannot be
  built outside quinn), killed by this mutant. Or Step 2's paragraph should name the gap and point to firm check (b) as its evidence.
* **m1**: "the release's `bbr` lost 4.2–12.4 MB in every visit (2 870–9 666 packets overflowed)" gives the range of the
  four cells' **medians**. The per-visit range is 2.27–13.79 MB and 1 564–11 785 packets. Every one of the 20 JIT20 B visits
  lost over 1 MB, so "blew up in every visit" holds. Say "median" in `bbr-cost.md` and in
  `docs/lines/transport.md`'s In-flight line, which repeats it.
* **m2**: LOSS's C→R was not judged in step 1 (2 congestive events under `cubic-classify`). Yet the arms show C
  overflowing the FIFO in every LOSS visit (113–141 packets, 0.24–0.33 MB). The arms' rows carry no drop log, so whether
  any of C's own overflow losses were skipped is **not measured**. The *theory* that none were is that a full 200-packet
  FIFO holds about 116 ms, far above q\* of about 5 ms. The result's limits say `loss` was not judged, but the verdict and
  the owner's paragraph do not tie that to C's own steady overflow. The host or phone run it recommends should carry the
  drop log, or the trace's attribution, for C.
* **n1**: the one disagreement in item 6 is Cubic's own recovery check (`cubic.rs` 174-179, quoted). After a skip,
  an event that the unit counts as opening can fall inside Cubic's recovery from a later cut on a non-opening event, so its
  window holds without a skip. Counting skips as "window held" can overcount by that: 1 of 326 here, 0 in the arms.
* **n2**: the table does not say that K's fill is `refillMs`, the window from the jump. `arms.py` says so, and item 3
  above gives the fill read from `fillMs`.
* **n3**: prediction 1's third term (C within 0.9–1.5 × B's calm visits) is not reported as held or failed. It held:
  C÷B is 1.07 on J1 and X.

Fixtures and limits of this review: the row's own rows only (`dbts_b1-q8-g8`/`dbts_b1`, the userspace relay, one 4-vCPU
container, 5 visits a cell, step 1 by `window-harness`). Nothing was re-run except the crate's tests, the server's flag tests
and the mutants, in this container. Nothing ran on the host, HOST-LOCK was not taken, and no gate was needed because nothing
was merged or built.

**For the owner, in plain words.** I checked the alternative to BBR from its raw data without reusing its scripts. Every number
it reports comes out the same, and its rule was fixed before any measurement. Its conclusion holds: on the lossy test link, the
modified Cubic is about two to three times faster than plain Cubic and only slightly slower than BBR, and it never loses BBR's
occasional several megabytes. That makes it worth trying on the lab host or the phone. Nothing in the product changes.

Two things to know before that next step:

* The code's tests would not notice if the part that feeds it round-trip times were broken. This run did work: its logs show
  the skips happening exactly where they should. But a test for that part is needed before the option goes anywhere near the
  product.
* On the lossy link the modified Cubic still overflows the queue a little in every visit. Nobody has checked yet that it
  slows down for those overflow losses rather than mistaking them for radio noise. Theory says it does. The next run should
  record which packets the link dropped, so this can be confirmed.

## Resume

2026-12-11 17:36 UTC: done. Findings above; no fix row (no blocker). DONE.log line appended.
2026-12-11 17:33 UTC: the rule 4b6ff239f precedes every row and its text is unchanged after; step 1 re-derived by an own script (drop log as truth, QUIC recovery rule): equal to classifier-1211.txt; step 3 re-derived (180 visits): every ratio, interval and loss in the table reproduced, the rule holds. Next: the crate against quinn-proto's Controller trait, mutants.sh re-run, then findings. Own scripts go to docs/queue/BBR-CUBIC-RANDOM-REVIEW/.
2026-12-11 17:31 UTC: claimed. Next: read the brief (docs/queue-2026-12-09.md rows BBR-CUBIC-RANDOM, its review, BBR-FILTER-FIX-REVIEW's form), claude/bbr-cubic-random 9f530ee2d; check the rule's commit precedes the rows, re-derive the classifier labels from the drop log and the arms' rows with a script of its own, re-run the mutants.
