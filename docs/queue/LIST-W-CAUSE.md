state: done
started: 2027-01-02 11:50 UTC
heartbeat: 2027-01-02 12:01 UTC
by: cPHH1eCq
outputs: claude/work-ledger, docs/queue/LIST-W-CAUSE/ at 9b08dc9bd4, no PR

## Plan

Decided by the brief: theory and the trial's rows only, no new run; the page is `docs/queue/LIST-W-CAUSE/page.md`.
1. Read ORDERED-LIST-ONLY-TRIAL's corrected page and its rows at c55, c725, f140 (cwnd, relay queue, landed, stop times).
2. Read the controller's code and quinn's send-window accounting on `claude/ordered-list-only-trial` (what W bounds).
3. Reconcile with LIST-IN-THEORY §4: compute, per link, bytes in flight, in the network queue and in the send buffer at the stop.
4. Why c55 and not c725; the f140 +24/+27 ms (cause or "not explained", with what would decide it).
5. PR 1108's ack-rate fix: what it changes in the controller's estimate, and so in the queue at the stop.
6. Ways to bound what is ahead: fixed W 2/4/6 MiB, W from the handshake RTT, anything simpler; each per link, worst case, code, controller assumption.
7. Predictions, sign and size, for LIST-W-ARMS. Every number labelled measured, derived or theory.
Checked by: each derived number recomputed from the rows by a script kept beside the page; the blind review.

## Resume

2027-01-02 12:00 UTC: 12:25 UTC: page.md, scripts and line entry pushed on the ledger. Next: recheck the numbers once, ledger.py done.
2027-01-02 11:57 UTC: 12:10 UTC: cwnd.py/ahead.py and their .txt pushed in docs/queue/LIST-W-CAUSE/ (ledger). Cause found: c55's window 3.6 BDP under published BBR, over 2 MiB; next: write page.md (cause, f140, PR 1108, ways, predictions).
2027-01-02 11:50 UTC: claimed. Next: the brief.

## Result

Done. `docs/queue/LIST-W-CAUSE/page.md` on the ledger (9b08dc9bd4), theory and ORDERED-LIST-ONLY-TRIAL's rows at `382e57a91e`, quinn-proto 0.11.19 read, no run; scripts ahead.py, cwnd.py, predict.py with their output beside it.
Cause (measured, read): what is ahead of a wanted frame is the network's bytes, at most min(C, W), plus the frame the loop is writing (it checks L only between frames and writes a frame whole). LIST-IN-THEORY §4 took C as R (m + a). quinn's BBR here keeps C at 3.6–4 × R·m (end cwnd; no loss, so bbr-bound passes it through).
c55: C 2.5–2.8 MB, over 2 MiB, so W = 2 MiB bounds it (rtt pinned at 165 ms, 2 frames ahead in 19 of 19 stops), and 6 MiB lets 2–4 ahead (rtt up to 497 ms = W), 0.17 s a frame. c725: C about 1.25 MB, under 2 MiB, so neither W binds.
f140 +24/+27 ms (derived): 6 MiB has 4 ahead at 77 ms each, 2 MiB 2 at 145 ms each (W-bound rate): +20 ms, plus 7 ms of first-landing phase.
PR 1108 (theory, its model): C becomes 2 × R·m, under every W tested on every link but f140, so the c55 cost goes (6 MiB −0.16 s there) and f140 is unchanged.
Ways (theory): fixed 2/4/6 MiB, the handshake rule, and re-reading the list between pieces. Each is given per link with its worst case under any controller, (min(W, R·m + B) + F) ÷ R, and its code. Only the last takes a whole frame off every stop (0.17 s at 103 Mbit/s, 0.86 s at 20), and it is a design change, not a W.
Predictions for LIST-W-ARMS (§5): r40, r150, f230 and c725 the same in every arm. c55 today: 2 MiB −0.11 s mean against 6 MiB, 4 MiB −0.03. c55 with PR 1108: all the same. f140: 4 MiB −0.07 s, the handshake rule +0.07 s.
Limits: simulated links, one relay, no loss, one container, headless Chromium, bbr-bound, ten rounds; C is an end-of-visit value; PR 1108's effect is its model's. A proposed line for LIST-DESIGN §W is in §6. No fix row: the controller's excess has PR 1108, and the frame being written is an accepted design cost.
How it serves the value statement: it names which wait at a stop is the window's and which is the controller's, so the reader's jump is not made slower by a wrong W.
For the owner: whether to open "re-read the list mid-frame" (the larger term) as a design question.
