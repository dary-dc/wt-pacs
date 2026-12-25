state: done
started: 2026-12-25 05:16 UTC
heartbeat: 2026-12-25 05:21 UTC
by: 95GA8vux
outputs: claude/ask-depth-by-link db6ba13f3, PR 839

## Resume

2026-12-25 05:21 UTC: 05:45 UTC: fix, test, evidence at claude/ask-depth-by-link c163d6318 (mutant fails 20 of 48, NaN). Next: line doc, gate --brief, PR 839 note, done.
2026-12-25 05:19 UTC: 05:30 UTC: B1 reproduced at 8176300a3 (probe-tail: 1 ms clock NaN 1 of 6 here, want stopped 0 of 6; 4 ms clock 4 of 4 stopped at 20 of 48). Next: Math.max(1, …) on headMs and frameMs in askDepth(), a 4 ms-clock test, mutate, push to claude/ask-depth-by-link.
2026-12-25 05:16 UTC: claimed. Next: the brief.

## Result

B1 closed on `claude/ask-depth-by-link` `db6ba13f3` (PR 839, draft into `claude/release-v0`; fix `c163d6318`).
Form (the brief's option 1): in `askDepth()` the trip and the mean frame gap each read as at least 1 ms, so the division is never 0/0; the depth is a whole number in [4, 16] on every input (*derived*). No flag; option 2 (`|| 4`) not needed.
Test `aCoarseClockKeepsTheDepthWhole` (*measured*, node in a container): a clock rounded to 4 ms, served link 0.3 ms round trip, 0 ms a frame, run of 16 then a want of 32: 48 of 48 land at depth 4, 3 of 3 runs. Mutant (floors removed): 20 of 48, depth `NaN`, fails.
Deviation from the brief: a 1 ms clock stopped none of 6 runs in this container (the review saw 2 of 4), so the test uses 4 ms, where the stop is 4 of 4.
The three depth tests still read 9 ±1, 4 and 16; rerun 2's depths cannot move: its times are well above 1 ms (*derived*). Consumer and cache tests pass; comment budget ok.
m1–m3 answered on `docs/client/evidence/ask-depth-by-link.md` §A clock coarser than the trip (scope: one informative reading a visit; the 4-gap mean chosen in-sample; state kept across a network change, not measured).
Gate: `scripts/gate.sh --brief` stops at prerequisites (no WASM build in this container; not installed, as the procedure says); CI did not run. Line docs within size merged onto `claude/release-v0` in a scratch tree.
Next: ASK-DEPTH-BY-LINK-FIX-2-REVIEW (blind).

For the owner: the viewer decides how many frames to ask for at once from two timings, how long an ask takes to come back and how far apart frames arrive. On a clock too coarse to see either, both read zero, zero divided by zero gave "not a number", and the viewer then asked for nothing and stalled. Each timing now counts as at least one millisecond, so that case asks for the minimum of 4 and the viewer keeps going; every case that was measured before gives the same number as before.
