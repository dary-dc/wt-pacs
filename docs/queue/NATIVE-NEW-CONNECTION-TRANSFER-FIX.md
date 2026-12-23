state: done
started: 2026-12-23 18:57 UTC
heartbeat: 2026-12-23 19:48 UTC
by: vqQEp8Gi
outputs: claude/native-new-connection-transfer ddf96f1a1, draft PR 775

## Plan

Decides: why the reconnect's new connection takes 0.40-0.66 s (bimodal) from the ask to the last byte of a 607 232-byte frame where the trial link gives R + X(F) = 0.32 s, and whether the product removes it with one server value or nothing (amended brief: option (b) dropped, (c) first).
Options, simplest first: (a) nothing: say the measured ramp, the move or nearby's depth covers it; (c1) start-up pacing from quinn's 333 ms initial RTT (pacer rate = window / smoothed RTT before samples settle); (c2) a receive window (stream or connection) below the frame; (c3) the ack rate (the client's ack delay or ack-eliciting threshold holding BBR's bandwidth estimate).
Read by source first (quinn-proto 0.11.19 as patched: pacing.rs, bbr, the client's TransportConfig, the server's), with each option's predicted shape per round trip.
Then a trace: the server's cc trace (window, bytes in flight, pacing per send) on the reconnect's new connection in W-jump, the trial's driver, same seed, arms interleaved, on a CI runner; its page section (first-version-trial.md §6) pushed before the counted run.
A fix only if one value explains it: built, mutated once, W-jump and W-read rerun 12 rounds interleaved against the default. Else (a) with the measured ramp.
Also: correct §5's "a new connection's congestion window starts small" sentence in place; the split is 10/14, not 9/15.
Output: claude/native-new-connection-transfer from claude/native-first-version-trial; draft PR into it.

## Resume

2026-12-23 19:47 UTC: 2026-12-23 19:47 UTC: run 51415129292 done, rows at a73d2b0d9. T1 T2 T3 T5 T6 hold; T4 holds for reconnect (median fall 0.108 s), refuted as worded for make-before-break (0.072 s). Fixed: every new connection's frame 0.339-0.341 s; W-read late 0/12 vs 4/12. Next: §6 results, design.md line, line doc, PR.
2026-12-23 19:37 UTC: 2026-12-23 19:37 UTC: run 51415129292 counted step done, traced step running. Next: artifact into lab/switch-client/rows/2026-12-23-new-connection-transfer/, results in §6.
2026-12-23 19:15 UTC: 2026-12-23 19:15 UTC: run 51415129292 (workflow at 129a5468b, page at ad291e2c1) built both servers, counted step running. Gate here stops at its prerequisites (no WASM client build in this container; gate.yml does not run on this branch); series-server tests, rows tests and comment budget pass. Next: artifact into lab/switch-client/rows/2026-12-23-new-connection-transfer/, results in §6.
2026-12-23 19:09 UTC: 2026-12-23 19:09 UTC: page §6 + fix (quinn-proto patch bbr-min-rtt-from-start, test a_new_bbr_starts_in_startup_not_probe_rtt) pushed at ad291e2c1 before the run; workflow native-new-connection-transfer.yml pushed 129a5468b, run started. Next: wait on the run (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/native-new-connection-transfer), download artifact into lab/switch-client/rows/2026-12-23-new-connection-transfer/, results in §6, design.md line, PR.
2026-12-23 19:03 UTC: 2026-12-23 19:20 UTC: by source (quinn-proto 0.11.19 bbr/mod.rs): probe_rtt_last_started_at starts None, so is_min_rtt_expired is true at the first non-app-limited ack batch and every new BBR (new connection, moved path) enters ProbeRtt at once (window 0.75 x estimated BDP, floor 4 MTU, >= 200 ms). Trial rows agree: frame 0 on the first connection also 0.38-0.48 s; warm frames 0.336 s. Next: page section 6 (protocol), patch + test, driver --servers/--trace, workflow; push page before the run.
2026-12-23 18:57 UTC: claimed. Next: the brief.

## Result

Done 2026-12-23. Cause found and fixed: quinn-proto 0.11.19's BBR reads its unset ProbeRtt stamp as an expired min RTT, so every new controller (new connection, moved path) entered ProbeRtt at its first ack batch (trace: window 5 304 bytes with 236 589 in flight, then ~145 000 for 200 ms + a round). Options (a) and (c)'s pacing, receive windows and ack rate ruled out by source and trace (srtt 81 ms at first data, no loss, old connection 0 kB on the mobile link).
Fix: patches/quinn-proto-0.11.19-bbr-min-rtt-from-start.patch (clock starts at build, as the BBR draft's BBROnInit; min RTT from the first sample); removes the start-up ProbeRtt; test a_new_bbr_starts_in_startup_not_probe_rtt, failed by the unpatched build.
Run 51415129292 (page §6 pushed first at ad291e2c1), one ubuntu-24.04 runner, emulated R 80 ms 20 Mbit/s no loss, default vs fixed interleaved, 216 runs, 0 misses, host under 31 % busy: T1 T2 T3 T5 T6 hold; T4 holds for reconnect (median fall 0.108 s), refuted as worded for make-before-break (0.072 s: less excess sampled, all of it removed).
Fixed: every new connection's frame 0.339-0.341 s (default 0.38-0.67); W-read late 0 of 12 (default 4 of 12); move less make-before-break -0.13 to -0.14 s, inside ΔX's band 12 of 12. Bytes as sent per byte needed unchanged: 1.075x reconnect arms, 1.009x the move.
Trial page §5 window sentence and 10/14 split corrected in place; design.md's move and nearby lines moved. B-cells and W-early not rerun.
Gate not run whole here (no WASM client build in the container; gate.yml not on this branch); series-server and telemetry tests, rows tests, comment budget pass; line doc 11 202 bytes.
Outputs: claude/native-new-connection-transfer ddf96f1a1, draft PR 775 into claude/native-first-version-trial; review row NATIVE-NEW-CONNECTION-TRANSFER-FIX-REVIEW already queued.
Owner: the patch changes the product server's BBR for every client, browser included; P2 now matches §4, so the move-or-offset choice is worth 0.13 s on a jump, not 0.3 s.
