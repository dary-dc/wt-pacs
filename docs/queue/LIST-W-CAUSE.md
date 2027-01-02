state: started
started: 2027-01-02 11:50 UTC
heartbeat: 2027-01-02 12:00 UTC
by: cPHH1eCq
outputs: claude/work-ledger, docs/queue/LIST-W-CAUSE/, no PR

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
