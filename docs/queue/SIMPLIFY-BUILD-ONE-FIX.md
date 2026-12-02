state: started
started: 2026-12-02 17:27 UTC
heartbeat: 2026-12-02 17:59 UTC
by: PAsJDMck
outputs: claude/simplify-build-one (PR 462)
## Resume
Pushed: 7d77de704 (B1 merge), 03a48bba2 (minor), bbb9de479 (decoder's own now). Gate full on 03a48bba2: every step OK to the docker rebuild (Docker Hub 429), absence checks OK by hand (SIMPLIFY-BUILD-ONE-FIX/gate.txt).
Timed 120 ABBA rounds 03a48bba2 vs 86f19817d (rows.jsonl, read.py): page fill 1.009 [0.985,1.035], worker fill 1.010 [0.985,1.037], pooled 1.010 [0.993,1.028], page first 1.022 [0.988,1.057], worker first 1.029 [1.001,1.059]; A/A page fill 1.010 [0.984,1.036], first 1.000.
Next: time bbb9de479 (tB) vs tip the same way, OUT rows-inline.jsonl, 120 rounds; then PR 462 body §Fix, line doc, done.
