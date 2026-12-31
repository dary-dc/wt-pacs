state: done
started: 2026-12-31 18:49 UTC
heartbeat: 2026-12-31 18:57 UTC
by: LEvM2fzN
outputs: claude/work-ledger docs/queue/BBR-HELD-STARTUP-FIX-REVIEW/ (b8387205bb), fix rows 5a75bba297; reviewed PR #1107 at 45f830f3bc; no PR

## Resume

2026-12-31 18:51 UTC: test 3/3 ok; mutant 'gate on first disjunct' survives 3/3 (8.36 MB < 2x initial), inverted killed 2/2: mutants.txt. Model run in progress: FIX_PATCH=/tmp/claude-0/fix.patch ab.sh > rows.tsv; next: compare rows, slow-deep-two 2 MiB s1 trace, findings
2026-12-31 18:50 UTC: patch read vs bbr/mod.rs and RFC 9002 §7.8: holds (pacing-blocked is not app-limited, conn/mod.rs:635). ab.sh pushed; running FIX_PATCH=<fix patch> ab.sh > rows.tsv, server test build running; next: test rerun + mutant, rows compared
2026-12-31 18:49 UTC: claimed; plan from brief: (1) read patch vs bbr/mod.rs + RFC 9002 §7.8, (2) test rerun + mutated, (3) wsim.rs rows recomputed incl. slow-deep-two 2 MiB s1 with WSIM_MODES=1; next: fetch quinn-proto 0.11.19 source
2026-12-31 18:49 UTC: claimed. Next: the brief.

## Result

Blind review of `claude/bbr-held-startup` at `45f830f3bc` (draft PR #1107): **the patch holds; the test does not hold to its claim**; fix rows BBR-HELD-STARTUP-FIX-2 and its review appended. Findings, rows and scripts: `docs/queue/BBR-HELD-STARTUP-FIX-REVIEW/` (findings.md, mutants.txt, ab.sh, rows.tsv).
Patch read against quinn-proto 0.11.19 (crates.io, checksum as pinned) and RFC 9002 §7.8 (quoted in findings): it gates only Startup's growth on `on_end_acks`'s flag; quinn counts a pacing-limited sender as not application-limited, as the RFC asks. No simpler form.
B1: the test passes 3 of 3 (window exactly the initial 4 194 304 B); the inverted gate is killed 2 of 2; a misplaced-parenthesis mutant (gate on the first disjunct only) **survives 3 of 3** at 8.36 MB, under the assertion's 2 × initial. Fix: assert the window equals the initial one (measured, one container, debug, loopback).
Model recomputed with the mode trace (wsim.rs + bbr-modes.patch, WSIM_MODES=1, order u p u p, spread 0): the fix's 2 moved rows reproduce (m1: one is session s0, not s1). The re-pointed case, slow-deep-two W 2 MiB s1, the only one of 80 traced BBR runs W holds in Startup: in both arms BBR is still in Startup at 10 s; the patch keeps the window flat at 3 307 kB (5 431 kB and growing without); queue, loss and use unchanged (model; no time a reader's). m2: the evidence and Decided line should say that.
CI on 45f830f3bc: lab, native, parts, deploy green; product gate running at review time. No line doc touched (a review has no output branch); BBR-HELD-STARTUP-FIX-2 updates it.
For the owner: the fix is right: BBR's window no longer grows while the list holds the sender back. Its test would also pass a subtly wrong fix, so it is tightened. On the one modelled link where this happens, BBR still stays in its start-up phase; the fix only stops the window growing, and nothing the network sees changes.
