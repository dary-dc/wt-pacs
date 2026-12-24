state: done
started: 2026-12-24 21:47 UTC
heartbeat: 2026-12-24 21:54 UTC
by: GbbuP7tc
outputs: claude/messages-by-metrics, 26fc4090f, PR 826

## Resume

2026-12-24 21:53 UTC: page corrected and pushed (e15ffc8b0); next: line doc transport.md, size check on merge into claude/ideal-protocol, gate --quick, done
2026-12-24 21:50 UTC: read the findings, link.rs (stopped() awaited per whole frame in Media::send), want-on-the-wire's slowest steps, recomputed whole-series entries with wantOrder (still middle 1 998 at 2 000; largest fitting 1 024 entries 1 026 frames); next: edit docs/design/protocol-metrics.md on claude/messages-by-metrics in place, push, then the line doc and done
2026-12-24 21:47 UTC: claimed. Next: the brief.

## Result

B1–B3 fixed in place in docs/design/protocol-metrics.md (claude/messages-by-metrics at 26fc4090f, PR 826 into claude/ideal-protocol, not merged); nothing run, no product code.
B1: "open" is finished and not yet acknowledged, read from quinn 0.11.11 `stopped()` (quoted verbatim from its source), which link.rs `Media::send` already awaits; "needs an observable not found" retracted in place. Theory: a buffered or in-flight frame is not written again, so the hold goes; duplicates left are frames acknowledged before the list arrived but not yet read by the page. One wait (not a loss) is named for the review: a frame the page let go and named again before its ack reached the server is skipped until the next want, or the 3 s re-dial. Also named: frames buffered and no longer named still go out (the owner's form of metric 4).
B2: metric 2 scored by the slowest step, with steps over 3 s and the sum beside it (post hoc, said so). r150 RETURN · SCROLL slowest: A unheld 2 734 · 3 114 ms, A+ 1 178 · 1 230, C+ 1 157 · 1 796 (measured, one 4-core cloud container, headless Chromium, dbts_b1 sizes as padded codestreams, medians of 4).
B3: cap (1 024 entries) kept apart from the refill threshold (bytes: rate × (RTT + 16 ms) + the next frame). Recomputed with wantOrder: still reader 1 998 ranges at 2 000 frames, largest series that fits 1 026; past it 2 lists (3 at K 54). The page's frame-count rule is gone.
Minors m1–m5 taken; a row name in the page removed. Line doc within 12 288 B on the merged tree; gate not run (docs only).
Recommendation, provisional until §6's trial: no candidate meets every deciding metric yet. Today's messages at their best stay what runs, and the list without the hold is now buildable.
For the owner: the first version said your list had to hold the server back because the library could not say what was still unsent. That was wrong: the server already knows when each image has arrived in full. Held back, both designs kept the longest step near 1–2 s, against 3 s for today's messages unheld, but slowed the whole scroll.
Owner decision: whether to build §6's trial (the list unheld on stopped(), against A at its best and A held, scored by the slowest step).
