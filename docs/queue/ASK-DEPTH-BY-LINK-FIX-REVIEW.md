state: done
started: 2026-12-25 01:27 UTC
heartbeat: 2026-12-25 01:32 UTC
by: 9pN9JSGD
outputs: claude/work-ledger d6f71b2ab (findings, fix row ASK-DEPTH-BY-LINK-FIX-2)

## Resume

2026-12-25 01:27 UTC: claimed. Next: the brief.

## Result

Not ready to merge: one blocker, fix row ASK-DEPTH-BY-LINK-FIX-2 and its review appended. Findings: `docs/queue/ASK-DEPTH-BY-LINK-FIX-REVIEW/findings.md`.
Read: PR 839 `claude/ask-depth-by-link` `8176300a3`; rig and rows on `claude/ask-depth-by-link-metrics` `50e771a93`.
The server's 16: every finite depth is clamped to [4, 16] (code); rows read 4 or 8 (recomputed).
B1 (measured, the tests' served link in node, page clock rounded to 1 ms, 0.3 ms trip, 0 ms a frame): a zero trip and four zero gaps give 0/0, `askDepth()` is NaN, and the want gets no asks: 2 of 4 wants stopped (33, 36 of 48); with `|| 4` after the clamp, 4 of 4 landed. Which real links and clocks give a zero trip is theory (a local link or a hop inside the app), not measured.
Pre-registered rule: rerun 2 kept it (pre-registered 00:38:50, first counted row 00:39:12, no calibration); every median, depth and bytes written for each byte taken recomputed equal (small DOWN 0.750; big DOWN 1.131, SCROLL 1.000, SCROLL-JUMP 1.170 on both arms). Rerun 1 changed its statistic after calibration, before counting, disclosed on the page, then ruled itself out.
Minors: m1 two depth readings a visit, the first 4 by construction (not the peak); m2 rerun 2's statistic was chosen on the same fixtures it was confirmed on (in-sample); m3 the trip and the gaps are never reset after a network change.
Code: tests pass, comment budget ok; mutants redone (clamp 64, fixed 4, second shortest gap, no head timing), each fails. Gate `--quick` stops at prerequisites (no WASM build in this container); CI did not run for this review. The line doc on the output branch is not touched: that branch is not this session's to push.
Plain words: the new rule for how many images to ask for at once works on the measured links and never asks for more than the server takes. But when the link answers faster than the page's clock can tell (it reads zero), the rule produces a non-number, and the viewer can stop asking for the images a reader jumped to. A one-line guard fixes it; ASK-DEPTH-BY-LINK-FIX-2 does that, then its review.
