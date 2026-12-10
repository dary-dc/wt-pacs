state: done
started: 2026-12-10 22:36 UTC
heartbeat: 2026-12-10 22:38 UTC
by: 1kKi3giS
outputs: claude/h2-arm-design f276431f0, a8d93c3d7 (docs/transport/delivery-prior-art.md §8.1.1 corrected in place, dated lines, the old text kept; docs/lines/transport.md one line); docs/queue/H2-ARM-DESIGN-FIX/sources.txt (the new source lines); nothing built, nothing run against the host, no PR
## Resume
2026-12-10 22:38 UTC: done. Nothing to resume. Next: H2-ARM-DESIGN-FIX-REVIEW (a session that wrote none of H2-ARM-DESIGN, its review or this fix), then H2-ARM-BUILD.

## Result
On claude/h2-arm-design from c55dea541, by docs/queue/H2-ARM-DESIGN-REVIEW.md §Result. Fixtures: none run; nginx release-1.29.0 read from
source (write filter, HTTP/2 stream creation, QUIC streams) and nginx.org's limit_rate, quoted in H2-ARM-DESIGN-FIX/sources.txt; the
review's own sources for the rest. Gate: docs only; scripts/check_links.py (0 unresolved) and check_personal_paths.sh run, the
rest of scripts/gate.sh not run (no code changed).
1. **B1, closed by the second way.** §Correction, K2 (new, before Loss-bound times): both nginx paths send the sixteen responses in
   turn (the review's quotes), so K2's stall is each stack's recovery, not HOL. New K2 prediction (theory): stall H ÷ S ×0.9-1.5 under
   loss1/loss3/burst1 (S overlaps the next response in at most ~22 % and ~13 % of loss events at 1 % and 3 %: window 1.22/√p = 12 and 7
   packets against ~54 a response, derived); the last frame as the table gives. The protocol's HOL difference is said **not tested**;
   K2's cell row, the expectation paragraph and What it decides carry dated pointers. The first way (limit_rate) was tried on paper and
   not adopted: its budget is whole seconds (limit = limit_rate × (ngx_time() − start_sec + 1) − sent), so sixteen paced responses
   burst together once a second and the idle reads as a stall in both arms; a rate low enough to spread 77.6 kB makes K2 rate-bound.
   S-stock's 64 KiB buffer named (interleaves in part; clean-40 only).
2. **m1:** SC2 reads each arm's connectStart→connectEnd against its own count first (S 0.5-1.5 RTT, H 1.5-2.5 RTT), voids by the side
   that misses; RFC 9000 §8.1's three-times limit quoted, S's first-flight bytes printed beside it; H − S kept after.
3. **m2:** RFC 9114 §1.2 quoted verbatim; the old wording kept with a dated note that it is not in the RFC.
4. **n1:** the job prints tcp_no_ssthresh_metrics_save with the host's TCP settings (1 by default, tcp_ipv4.c v6.8); 0 voids H's K0, K1.
Nothing else changed in §8.1.1.

**For the owner, in plain prose.** The plan compared HTTP/2 and HTTP/3 partly by downloading sixteen frames at once under packet loss,
expecting HTTP/3 to stall less because each of its downloads is independent. The server we use sends the sixteen one after another in
both protocols, so a lost packet holds up the page in both, and the test cannot show that difference. I looked at making the server
send them side by side with its rate limit, but that limit works in whole seconds: all sixteen would burst together once a second and
sit idle in between, which looks like a stall in both protocols. So the plan now says plainly that this part of HTTP/3's advantage is
not tested here, and predicts the sixteen-frame cell from how the server really sends (about the same stalls in both). *Corrected 2026-12-10 22:57 UTC (H2-ARM-BUILD, by H2-ARM-DESIGN-FIX-REVIEW M1; the sentence kept): not the same: nginx re-sends a lost HTTP/3 packet only after what it has already queued, so HTTP/3 will likely stall longer in that cell, for nginx's reason, not the protocol's; §8.1.1 now predicts HTTP/2 ÷ HTTP/3 stall ×0.2-0.9.* The other
corrections are small: each side's connection setup is checked on its own, a quote is fixed, and one kernel setting is printed.
Nothing is measured yet; nothing for you to decide.
