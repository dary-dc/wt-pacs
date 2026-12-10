state: done
started: 2026-12-10 22:13 UTC
heartbeat: 2026-12-10 22:18 UTC
by: enTfGG95
outputs: findings here; docs/queue/H2-ARM-DESIGN-REVIEW/sources.txt (the source lines read); claude/h2-arm-design c55dea541 (docs/lines/transport.md, one line); fix rows H2-ARM-DESIGN-FIX and -FIX-REVIEW appended to docs/queue-2026-12-09.md; nothing built, nothing run against the host
## Resume
2026-12-10 22:18 UTC: done. Nothing to resume. Next: H2-ARM-DESIGN-FIX (B1, m1, m2, n1), then its review; H2-ARM-BUILD waits on it.
2026-12-10 22:13 UTC: claimed (docs/queue-2026-12-09.md: nothing stalled; HOST-ASK-QUEUE-L and EGRESS-TEST-ONE-RUN-REVIEW running; TCP-WAYS-RUN's needs met but it holds HOST-LOCK, held by PHONE-ROUND-SITTING-CELLULAR with a live heartbeat and HOST-ASK-QUEUE-L waiting first, so not taken; this row next, its input claude/h2-arm-design 3530cc09a unmoved since 21:29). Next: read §8.1.1 on claude/h2-arm-design blind, check each source quote, the setup checks, like for like.
## Result
Read blind: claude/h2-arm-design 6e200dc50..3530cc09a (docs/transport/delivery-prior-art.md §8.1.1, one line of docs/lines/transport.md)
against its row. Fixtures: none run; Linux v6.8, nginx release-1.29.0, RFCs 9000/9001/9114/9308/9438, ip-route(8) read from source
(the lines in H2-ARM-DESIGN-REVIEW/sources.txt). Checked and holding: every kernel quote (TCP_INIT_CWND, HyStart, tcp_ca_openreq_child's
RTAX_CC_ALGO, the CAP_NET_ADMIN autoload, BBR's loss/policer/pacing comments, the 200/120 % pacing ratios), ip-route(8)'s congctl lock,
RFC 9001 §2.1, RFC 9114 §1.1, RFC 9308 §2, RFC 9438 §4.6; the Mathis arithmetic (0.94 and 0.54 Mbit/s; 4-7 s, 10-18 s); S-stock's 3.5
Mbit/s; SC2 as 3 against 2 round trips; the GSO split before netem (the helper's tbf) also covers TCP's TSO; netem orphans every
delayed or rate-limited skb (sch_netem.c), so TCP Small Queues cannot hold H's queue below the UDP arms' in any profile but policer-10.
1. **B1 (blocker): K2 cannot show head-of-line blocking on this server.** Both nginx paths send the sixteen responses in turn, not
   interleaved: QUIC turns a stream's whole buffered body (up to http3_stream_buffer_size, 4m in S) into one STREAM frame at the tail of
   a FIFO, and re-queues a lost one at the tail (ngx_quic_stream_flush, ngx_quic_queue_frame, ngx_quic_resend_frames); HTTP/2 keeps the
   order of frames of equal rank and weight (ngx_http_v2_queue_frame). With one response on the wire at a time, a loss stalls the page
   in S too until the sender passes that response's end (about 54 packets a frame against a loss-bound window of tens), so the
   "H's ×3 or more of S's" stall predictions and "none for S while another stream is delivering" have no source here, and a near-1
   reading would be misread as "HOL costs nothing". The owner-facing correction ("better under loss ... as stalls") rests on it.
   Fix: either make K2's responses run together in both arms (e.g. nginx `limit_rate` on K2's location so sixteen paced responses
   share the cap, the same for H and S, its source quoted) and keep the prediction, or state the scheduler from these sources, predict
   K2 from it, and say the protocol's HOL difference is not tested here; S-stock's 64 KiB buffer interleaves in part and is named either way.
2. **m1:** SC2 reads only H − S, so a failure cannot say which side moved. S's first flight is capped at three times the client's
   bytes (RFC 9000 §8.1, quoted in sources.txt); a certificate chain past it costs S a round trip and voids every segment with the
   setup sound. Read each arm's connectStart→connectEnd against its own count (S 1, H 2 round trips) and void by the side that misses.
3. **m2:** "reliable, in-order, per-stream delivery" (RFC 9114 §1.2) is not in the RFC; §1.2 says "By providing reliability at the
   stream level and congestion control across the entire connection, ..." Quote it verbatim.
4. **n1:** print `tcp_no_ssthresh_metrics_save` (1 by default since v5.6; 1 in v6.8's tcp_ipv4.c) with the host's TCP settings: if 0,
   every fresh H connection starts from the last one's ssthresh, which S has no equivalent of.
5. Not checked: the host-time estimates beyond the arithmetic (loss-bound rounds may run longer than 48 and 78 s: four K1 and three K2
   checks at 4-18 s each); flagged for the build, not a finding.

**For the owner, in plain prose.** A second session checked the plan to compare HTTP/2 and HTTP/3 from the same server. Its sources
are right and its setup checks are sound, with one exception that matters: the plan's way of showing HTTP/3's advantage under loss
(sixteen downloads at once, where HTTP/2's single TCP stream makes one lost packet hold up all of them) assumes the server sends the
sixteen side by side. Reading nginx's code shows it sends them one after another, in both protocols. Then a lost packet holds up the
page in both, and the test would find "no difference" for the wrong reason. The fix is small (make the downloads run side by side, or
change the prediction and say the effect is not tested). Nothing is measured yet; nothing for you to decide.
