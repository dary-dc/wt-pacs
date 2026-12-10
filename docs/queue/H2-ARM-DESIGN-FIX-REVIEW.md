state: done
started: 2026-12-10 22:52 UTC
heartbeat: 2026-12-10 22:55 UTC
by: Fuc1JjMz
outputs: findings here; docs/queue/H2-ARM-DESIGN-FIX-REVIEW/sources.txt (nginx lines read), k2_stall.py and k2_stall.txt (the model, theory); claude/h2-arm-design 443a29ce0 (docs/lines/transport.md, one clause); nothing built, nothing run against the host, no PR, no fix row
## Resume
2026-12-10 22:55 UTC: done. Nothing to resume. Next: H2-ARM-BUILD (no blocker open); M1 below is to be folded into §8.1.1 before any K2 row.
## Result
Read blind: claude/h2-arm-design c55dea541..a8d93c3d7 (§8.1.1 of docs/transport/delivery-prior-art.md, one line of docs/lines/transport.md) against
docs/queue/H2-ARM-DESIGN-REVIEW.md. Fixtures: none run; nginx release-1.29.0 read from source (sources.txt here and the fix's and review's); the K2 model a
constant-window Mathis sketch (16 responses x 54 packets, no CUBIC cut, no reordering), **theory**, not a measurement.
1. **B1 closed.** No K2 prediction or plain-words line now rests on responses interleaving: §Correction, K2 states the in-turn scheduler from source, the
   HOL difference is "not tested" in the cell row, the expectation paragraph and What it decides, each a dated line with the old text kept. The
   limit_rate rejection holds against the quoted write filter (a second's bytes at once, then a delay).
2. **M1 (major, new, opened by the fix; not a blocker: no verdict reads K2's stall and the prediction can be corrected before any row).** The new
   prediction "stall H ÷ S ×0.9-1.5" and "a loss stalls the page in S as in H until the sender passes that response's end" leave out a source the
   review already quoted: ngx_quic_resend_frames puts a lost STREAM frame at the tail of ctx->frames, and ngx_quic_stream_flush has queued every
   response whole (only the peer's flow control limits it), so the resend waits behind the responses still unsent. In S the page's gap after a loss
   is the rest of that response's sending, (packets left) ÷ window, up to ~4.5 RTT at 1 % and ~7.7 at 3 %; in H the kernel resends first, one
   recovery, ~1-1.25 RTT. The model gives median stall H ÷ S 0.65 (1 %) and 0.43 (3 %) (k2_stall.txt; CUBIC's cut lengthens S's gap further), so
   the fix's range is probably the wrong side of 1. "K2's stall is each stack's recovery" is H's; S's is nginx's queue order. Owed before any K2 row,
   by H2-ARM-BUILD or the run: the prediction and its reason rewritten (dated, the old kept), and the fix's plain words ("about the same stalls in
   both") corrected for the owner.
3. **m1 closed:** each side read against its own count (S 0.5-1.5, H 1.5-2.5 RTT), void by the side that misses; RFC 9000 §8.1 quoted verbatim.
   n (note): if S's first flight is over three times the client's Initial bytes on every dial, every segment voids; the build prints the flight once
   before the run so that is seen early.
4. **m2 closed:** RFC 9114 §1.2 verbatim, the old wording kept with its dated note.
5. **n1 closed:** tcp_no_ssthresh_metrics_save printed, 0 voids H's K0, K1. Note: K2's 1.24 MB is within slow start's reach as K1's is; void it too.
6. Nothing else changed in c55dea541..a8d93c3d7 (two files, the stated places only).

**For the owner, in plain prose.** The plan's corrections hold: it no longer claims the sixteen-download cell shows HTTP/3's advantage under loss,
and the smaller fixes are right. One new point: the fix guessed the two protocols would stall about the same in that cell, but nginx's HTTP/3
re-sends a lost packet only after everything else waiting to go, so a loss there leaves the page waiting until the rest of that download has been
sent, which is usually longer than TCP's quick re-send. HTTP/3 will likely show longer stalls in that cell, for a reason that is nginx's, not the
protocol's. The prediction is to be rewritten before that cell runs. Nothing is measured; nothing for you to decide.
