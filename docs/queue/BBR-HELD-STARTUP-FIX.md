state: started
started: 2026-12-31 18:30 UTC
heartbeat: 2026-12-31 18:46 UTC
by: 4VN8eBu4
outputs: claude/bbr-held-startup 45f830f3bc, PR #1107

## Resume

2026-12-31 18:46 UTC: 2026-12-31 18:46 UTC: draft PR #1107, line doc (45f830f3bc); server tests running by hand (gate stops at the WASM prerequisite); next: their result into gate.log, ledger.py done
2026-12-31 18:44 UTC: 2026-12-31 18:44 UTC: evidence + design line pushed (a371186ff2); the review's note (B1) agrees with the model rows: c725 never held in Startup; no new fix row (LIST-LIMIT-AND-CONTROLLER-FIX (5) re-points). Next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/BBR-HELD-STARTUP-FIX/gate.log, draft PR, line doc, done
2026-12-31 18:43 UTC: 2026-12-31 18:43 UTC: model rows pushed (f08ffd5bb7): patch moves 2 of 416 rows, none worse (spread 0, deterministic); c725 2 MiB was never held Startup in the model: ProbeBw, window grows by ack height. Next: evidence file + design.md line, gate, draft PR, fix row for ProbeBw growth, line doc, done
2026-12-31 18:38 UTC: 2026-12-31 18:38 UTC: ab.sh pushed to the ledger (e1b400ad62); running it: docs/queue/BBR-HELD-STARTUP-FIX/ab.sh > rows.tsv; next: compare arms, evidence file, line doc, draft PR
2026-12-31 18:37 UTC: 2026-12-31 18:37 UTC: test pushed (c8250ebc10): passes 14/14 patched, fails 5/5 with the patch left out of WHAT; next: wsim.rs rerun patched vs unpatched, interleaved, seven links (docs/queue/LIST-LIMIT-AND-CONTROLLER/run.sh)
2026-12-31 18:32 UTC: 2026-12-31 18:32 UTC: patch pushed on claude/bbr-held-startup (6d556da616); next: server test (W 64 KiB under BBR's 240 kB initial window, loopback, cwnd must stay), mutate, then wsim rerun
2026-12-31 18:30 UTC: claimed. Next: the brief.

## Result
