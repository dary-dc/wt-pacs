state: started
started: 2027-01-02 12:05 UTC
heartbeat: 2027-01-02 12:08 UTC
by: gqeJy5ri
outputs: (none yet)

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
