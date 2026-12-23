state: done
started: 2026-12-23 13:33 UTC
heartbeat: 2026-12-23 13:42 UTC
by: F4KAejqr
outputs: claude/wt-start-window-read 1cf3b2aa2, draft PR 744 into claude/wt-start-probe-rtt

## Resume

2026-12-23 13:41 UTC: Page §13-14 pushed at 1914c3664; next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/WT-START-WINDOW-READ/gate.log, then draft PR into claude/wt-start-probe-rtt and ledger.py done.
2026-12-23 13:39 UTC: Step 2 done: server/tests/bbr_window.rs reproduces the frozen window offline (patched 241 300 B, min_rtt 0ns; today's 10 001 300 B, 40ms); mutants: the proposed fix (min_rtt.is_zero() in on_ack) on the lab patch fails it, the default build without the expiry clause fails it. Next: late-quic-start.md §13-14, design.md line, line doc, draft PR into claude/wt-start-probe-rtt.
2026-12-23 13:36 UTC: Step 1 read (quinn-proto 0.11.19 bbr/mod.rs): with the clock at start BBR's min_rtt stays 0 (Duration default; on_ack's 'min_rtt > rtt.min()' never holds from 0, expiry false 10 s), so get_target_cwnd returns init_cwnd and after full bandwidth cwnd = min(init_cwnd + max_ack_height, ...): the 0.25-0.36 MB. Traces agree (exit windows 240000+48..116 KB). Next: replay test in server/tests on claude/wt-start-window-read capturing an RttEstimator (initial_rtt 40 ms) from a loopback quinn connection, then the page section.
2026-12-23 13:33 UTC: claimed. Next: the brief.

## Result

Done. Why quinn BBR's window stays at 0.25-0.36 MB after Startup with the ProbeRtt clock at the start (late-quic-start.md §13, §14 on claude/wt-start-window-read, draft PR 744 into claude/wt-start-probe-rtt):
- Derived from quinn-proto 0.11.19 bbr/mod.rs, quoted verbatim: BBR's min_rtt starts at zero and on_ack (l. 411) sets it only when the ProbeRtt clock has expired or a sample is smaller. The patch starts the clock, so for 10 s min_rtt stays 0, get_target_cwnd returns init_cwnd (240 000 B), and after full bandwidth calculate_cwnd pins the window at 240 000 + max_ack_height. The pacing rate never reads min_rtt and does not limit sending (quinn paces from the window), hence 2.4-3.0 Gbit/s. quiche's MaybeUpdateMinRtt has "|| min_rtt_.IsZero()", which quinn dropped.
- §11's traces agree: all 7 frozen visits entered Drain at 240 000 + 48-116 KB.
- Measured offline: server/tests/bbr_window.rs replays a modelled 1 Gbit/s, 40 ms link. Patched build: 241 300 B, min_rtt 0 ns. Today's build: 10 001 300 B, 40 ms. Two mutants fail it (the default build without the expiry clause; the patched build with the fix). The gate's feature step runs it.
- Today's bbr cannot do the same (theory): its first ack fills min_rtt. §11's WT windows end at 13.9-28.7 MB.
- Reported, not this defect: Startup compares cwnd_gain, not cwnd, with its target (l. 327; quiche uses cwnd), so Startup's window grows without a ceiling (35-39 MB seen). Nothing measured shows a cost, so no fix row: it bears on the owner's controller decision (§9).
- Fixtures: a modelled link (no queue, no Chrome, one ack per packet). It shows the mechanism, not a visit's time. Plan step (3), a rig run, was not needed and not run.
- No fix row: the patch is lab only, and the brief asks for a fix proposed, not built.
For the owner: our lab patch left BBR's round-trip estimate at zero, so BBR sized its window from its 240 KB start. A one-line "take the sample while zero" rule (Google's original has it, quinn left it out) fixes this offline. Owner's word: rerun §10 with that line?
