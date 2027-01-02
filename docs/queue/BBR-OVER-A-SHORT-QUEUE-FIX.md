state: done
started: 2027-01-02 12:48 UTC
heartbeat: 2027-01-02 12:52 UTC
by: 1UwG5tvJ
outputs: claude/bbr-bound-delivered a8f8f61ae8, PR 1117; ledger page

## Resume

2027-01-02 12:51 UTC: a8f8f61ae8 on the branch; ledger page 5decb32f6b. Next: PR 1117 body (trade, not without PR 1108), then done.
2027-01-02 12:50 UTC: f38d47a37f on claude/bbr-bound-delivered: evidence, design.md line, line doc (12 286 B). Next: ledger page corrected in place, PR 1117 body, gate --quick.
2027-01-02 12:48 UTC: Read the findings, page, evidence and rows; every B1/m figure confirmed in model.tsv, drops.txt, steps.txt. Next: edit the evidence file, design.md line, line doc on claude/bbr-bound-delivered, then the ledger page, then PR 1117's body.
2027-01-02 12:48 UTC: claimed. Next: the brief.

## Result

Done 2027-01-02, words only, no code change, no run. On `claude/bbr-bound-delivered` `a8f8f61ae8` (PR 1117 updated): the evidence file,
the `design.md` line and the line doc; on the ledger, `docs/queue/BBR-OVER-A-SHORT-QUEUE/page.md` corrected in place, each change marked.
B1: the fix stated as a trade from `model.tsv` (rows read back): gains at r150 (loss 31 → 22 %, 4.7 → 2.0 % with PR 1108), costs r150's
0–2 s use 0.718 → 0.677 (n) and 0.808 → 0.795 (u), ≈ 80 and 26 ms of link time (derived), and r40's 2–12 s loss 5.0 → 11 % with the
sampler that ships; "costs nothing found", "use … unchanged", "without slowing anything down" corrected, not dropped. PR 1117's body says
it is not to be taken without PR 1108. m1: the draft's rule scoped to Startup; the ProbeBW rule quoted from §5.5.10.2 (lines 3442–3443,
draft sha256 2647ced7…). m2–m4: §2's ranges as `drops.txt` and `steps.txt` give them (D named; r40's later drops; the reader's cost
−242 to +267 ms, not a cost shown). m5: `lab-levers` and "a decision page next" back; the line doc is 12 286 of 12 288 bytes.
Fixtures: the author's rows and model only (the relay at 20 Mbit/s, headless Chromium, MTU 1 200 model); nothing rerun on a link.
Gate: `scripts/gate.sh --quick` stops at its prerequisites here (no WASM build); the line-doc size step run by hand, green
(`docs/queue/BBR-OVER-A-SHORT-QUEUE-FIX/gate.log`); CI runs on PR 1117.
For the owner: the earlier write-up said the fix was free; it is not. In simulation it trades a slightly slower first two seconds on
the slow far link, and more loss on the nearer link with today's bandwidth estimate, for fewer losses later on the slow far link.
It only makes sense together with PR 1108. Whether to keep it is yours; BBR-OVER-A-SHORT-QUEUE-FIX-REVIEW is next.
