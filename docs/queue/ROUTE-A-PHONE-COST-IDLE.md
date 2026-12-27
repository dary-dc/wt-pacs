state: done
started: 2026-12-27 18:28 UTC
heartbeat: 2026-12-27 18:32 UTC
by: qv2HRBSL
outputs: claude/work-ledger b3c8f71240; claude/route-a-phone-cost-idle 5b33cfccf4; draft PR 1070

## Resume

2026-12-27 18:31 UTC: Record corrected on claude/work-ledger b3c8f71240 (by-sample table, tool, output); README 3 places + line doc on claude/route-a-phone-cost-idle 5b33cfccf4. Next: scratch-merge onto app-docs-gather, line-doc size, links; draft PR; done.
2026-12-27 18:30 UTC: Claimed; recomputed by sample from visits.tar.gz (brief's reading holds: 2nd sample (a) 7.70 vs (c) 7.31, ratio 1.05 (0.98-1.09); Chrome +0.97 s after, browser process+helpers). Next: tool + record correction on claude/work-ledger, README (3 places) on claude/route-a-phone-cost-idle from route-a-phone-cost-joined 602b2245ec.
2026-12-27 18:28 UTC: claimed. Next: the brief.

## Result

Text and a recomputation only; nothing run on a phone or the lab host. The brief's reading reproduces exactly from `visits.tar.gz` (28 counted visits; the tool's last-sample sum equals `cpu_ticks` in all 28).
* *Measured*, (a) ÷ (c) processor: 1.05 (0.98–1.09) at the second sample after launch (4.3–4.4 s, 1.2–3.3 s after the fill's end); 0.93 (0.88–0.99) at the visit's end. By round at the fill's end: 1.01, 1.06, 1.08, 0.98, 1.02, 1.09, 1.05.
* In the 13 s between, Chrome adds 0.97 s (0.81–1.14): its browser process 0.76 s, its helpers 0.19 s, its page's renderer 0.01 s. (a) adds 0.09 s. Chrome's lead is its own idle work. Up to the fill's end, (a) costs a few per cent more.
* (a) ÷ (d) is 1.82 and (a) ÷ (b) 1.01 at the fill's end. Every bound holds at both moments; the protocol still reads "stands".
* The record (`b3c8f71240` on claude/work-ledger) has a by-process table for the four arms at both moments, plus `ROUTE-A-PHONE-COST-IDLE/tools/idle.py` and `by-sample.txt`. Old words quoted.
* `docs/app/README.md` corrected in three places: §Results' row, gap 1, §In plain words. It is on claude/route-a-phone-cost-idle at 5b33cfccf4, stacked on PR 1069: draft PR 1070 into claude/app-docs-gather.
* What the run cannot say:
  - how the seconds before the fill's end split between start-up, page and paint;
  - whether the link explains (a)'s cost. *Derived*: the links sitting's per-GiB gap of the loopback WebSocket over `journal`, applied to (a)'s 0.065 GiB, is 0.66–0.81 s. That is near the spread between rounds (0.37–1.10 s).
* No other page repeats the S23 ratio. The emulator's 0.953 is another run, and its page says it decides nothing; it is left as is.
* Gate: the full gate was not run here (the WASM prerequisite is missing). On a scratch merge, line-doc size, links and personal paths match the base. CI did not run.
* Fixtures: one S23, one series, close 5 GHz Wi-Fi, one day, cold visits, samples 2.2 s apart, loopback WebSocket arm.
For the owner, in plain words: the earlier page said route A used slightly less processor than Chrome. That held only because the count ran for 15 s after the pictures were in, and Chrome keeps working on its own during that time. Counted up to the moment the pictures are in, route A uses about 5 % more processor than Chrome. That is still well inside every limit, so nothing about the choice changes.
