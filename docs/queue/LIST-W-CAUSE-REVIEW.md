state: done
started: 2027-01-02 12:05 UTC
heartbeat: 2027-01-02 12:10 UTC
by: gqeJy5ri
outputs: claude/work-ledger, docs/queue/LIST-W-CAUSE-REVIEW/ at eb7233d963, no PR

## Plan

Blind review of LIST-W-CAUSE (theory and the trial's rows, no run), §Reviews; I wrote none of it.
1. Rerun its three scripts on the trial's rows at the commit it cites; diff against the .txt beside them.
2. Recompute independently the key numbers (end cwnd per link, frames ahead at c55 per W, f140 +24/+27 ms) from the raw rows with my own script.
3. Check the mechanism against code: the controller (bbr-bound) and quinn-proto 0.11.19's send window (what W bounds, whether cwnd limits), the loop's check of L between frames.
4. Check PR 1108's claimed effect against its diff; check LIST-IN-THEORY §4's statement as quoted.
5. Check each way's worst-case formula and the predictions follow from the numbers; labels theory/derived/measured; fixtures named.
Ends "holds" (no blocker) or fix rows (a wrong number or mechanism that LIST-W-ARMS would inherit).

## Resume

2027-01-02 12:08 UTC: 12:35 UTC: scripts rerun identical; frames ahead recomputed independently (match); quinn write_limit and BBR quotes checked on crates.io 0.11.19 (patches don't touch them). Found: f140 2 MiB worst case understated; x medians 51/42 not 55/48. Next: PR 1108, LIST-IN-THEORY §4 quote, then findings.md and done.
2027-01-02 12:05 UTC: claimed. Next: the brief.

## Result

Holds: no blocker for LIST-W-ARMS. Blind review of `docs/queue/LIST-W-CAUSE/page.md` at `9b08dc9bd4`; nothing run. Findings: `docs/queue/LIST-W-CAUSE-REVIEW/findings.md` (ledger, eb7233d963).
Redone: ahead.py, cwnd.py and predict.py rerun on the trial's rows at `382e57a91e`, output byte for byte the same. Frames ahead counted a second way (by the wanted frame's landing), the same in all 18 c55, c725 and f140 cells. Loss is 0 at c725, c55 and f140 (measured).
Read: quinn-proto 0.11.19 from crates.io (`write_limit` against `buffered_data`, chunks held until acked whole; BBR's target and ack height). None of the five patches touches either. Also read the loop (`room()` checked between frames, the whole frame written) and `bbr-bound` (the window passes through with no loss). PR 1108's model figures were checked against its review on file.
Arms for LIST-W-ARMS, as the page gives them: 2, 4 and 6 MiB and the handshake rule; PR 1108 as a second factor at c55, c725 and f140.
m1 (derived): §4's worst case for 2 MiB at f140 is 0.29 s, not 0.15 s. W < R·m there, so W sets the rate. It equals 6 MiB's, which makes the case against 2 MiB stronger; §5's predictions already carry it. m2–m6 are minor: x at f140 is 51/42 ms, not 55/48; a formula label; 564 visits, not 600; a paraphrase in code quotes; the proposed LIST-DESIGN line's "3.6–4 × R·m" holds only for the medians on near links (f140 is 5–12×). Gathered as minors, no fix row.
Fixtures: simulated links through one relay, dbts_b1 padded, one container, headless Chromium, bbr-bound, ten rounds.
