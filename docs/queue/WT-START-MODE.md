state: done
started: 2026-12-23 01:19 UTC
heartbeat: 2026-12-23 02:36 UTC
by: 2PjQsuY5
outputs: claude/wt-start-mode 7b13f68b2, draft PR 703

## Resume

2026-12-23 02:12 UTC: 02:12 UTC: run 1 (51221572506) rows + page §6 at 70f7bb7b5: modes absent (1 slow of 40), the net log tripled Chrome's IO cost and overflowed its socket; the slow visit sat 200 ms in bbr's start ProbeRtt (theory e). Stage 2 (§7, pre-registered at 70f7bb7b5): WT traced vs WTu untraced, no net log, running at 7fef49c07. Next: wait, download rows to lab/wt-start-mode/rows/, split.py, §8 results, §9 owner, design.md, line doc, fix row if (e) shown, PR.
2026-12-23 01:46 UTC: 01:46 UTC: page 17abb6bce (§4 as built after smoke 51219355388; (c) signature fixed before any counted row); counted run at 110b26336 on the runners (a first counted start at 8ca375216 cited a page without §4 and was cancelled before setup, no row). Next: wait for the run, download artifact into lab/wt-start-mode/rows/ (rows + cc/path traces), split.py, §6 results, design.md line, line doc, PR.
2026-12-23 01:32 UTC: 01:32 UTC: 589656956 page (decision, theories a-d, signatures, reading); 61e7afcdf harness (run.mjs --trace, lab/wt-start-mode reduce/split + tests, 16 mutants killed, workflow) pushed, smoke on runners. Next: read smoke, fix page §4 with seed and page commit, plan.json counted, wait, split.py, results.
2026-12-23 01:19 UTC: claimed. Next: the brief.

## Result

Done 2026-12-23: `claude/wt-start-mode` 7b13f68b2, draft PR 703 into `claude/fast-link-run`; page `docs/transport/evidence/late-quic-start.md` (§1–§3 pushed at 589656956 before any row; §4 fixed after the smoke at 17abb6bce; §7 pre-registered at 70f7bb7b5 before its rows).
Fixtures: GitHub ubuntu-24.04 runners, Chrome 158 headless, netem+tbf on a veth pair, 1000 Mbit/s · 40 ms, dbts_b1 frames 0-15 and 40, quinn-proto 0.11.19 `bbr`; 80 counted visits, none failed. Times only between visits of one run.
Run 1 (51221572506, Chrome's net log on): 1 of 40 slow, so the modes could not be split (§1). Measured: the net log tripled Chrome's IO cost per MB (16.1 vs 4.6 ms/MB) and its socket dropped 3 843-11 763 datagrams in every visit (0 in FAST-LINK-RUN). The observer removed the mode.
Stage 2 (51225691930, no net log, traced WT against FAST-LINK-RUN's untraced build WTu): slow in 16 of 20 and 11 of 20 (Fisher p 0.18). F0 197 vs 500 ms; a slow plain fill takes ~1.75x a fast one.
Shown, theory (e): quinn's BBR enters ProbeRtt at its first acknowledgement (source: `is_min_rtt_expired` `.unwrap_or(true)`). When its first bandwidth sample is low, it holds ~117 KB per round trip for ~200 ms: >=150 ms at a window under 1 MB in 15 of 16 slow visits and 0 of 4 fast ones. (a), (b) and (d) refuted; (c) not read.
Action: WT-START-PROBE-RTT-FIX (the patch plus a run of today vs patched) and its review appended, **held** for the owner's word, as the brief says (proposed, not built).
Code: lab only (run.mjs --trace/--net-log/--server-untraced, arm WTu; lab/wt-start-mode reduce/split with tests, 26 mutants killed; cc_trace rows gain start_ns and latest_us, 2 mutants killed). Nothing in server/src.
Gate: the whole gate cannot run here (WASM pkg missing; log docs/queue/WT-START-MODE/gate.log). Its affected steps pass.
Owner: (1) the quinn-proto patch would start BBR's ProbeRtt clock at the connection's start (`probe_rtt_last_started_at = Some(now)` in `BbrConfig::build`); release WT-START-PROBE-RTT-FIX or not. (2) design.md §Decided names `cubic-restart` as the default controller, but the code's default is `bbr`.
