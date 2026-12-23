state: done
started: 2026-12-23 19:50 UTC
heartbeat: 2026-12-23 20:03 UTC
by: aE1tq8aA
outputs: docs/queue/NATIVE-NEW-CONNECTION-TRANSFER-FIX-REVIEW/findings.md (885fa898c); PR 775 ready to merge at ddf96f1a1, not merged

## Plan

Decides: whether PR 775 (claude/native-new-connection-transfer at ddf96f1a1) is ready to merge into claude/native-first-version-trial, or which fix rows it needs.
Checks, by §Reviews (measurement and code):
1. The trace against the rows: re-read the traced runs' cc rows; does the ProbeRtt entry (window 5 304 B, ~145 000 B for 200 ms) show in them, and does the source (quinn-proto 0.11.19 bbr/mod.rs) say what the page says.
2. The page §6 pushed before the first counted run (ad291e2c1 before run 51415129292's start), the workflow the run used, its commit.
3. The rows are what the page says; recompute T1-T6, the 0.339-0.341 s frames, W-read late 0/12 vs 4/12, bytes per byte needed, from the raw rows.
4. The fix against the design rules: one value or the simplest form, what it removes; its test fails on the unpatched build (mutant redone), and a second mutant.
5. Nothing outside the brief changed (diff against the base); claims stay inside the fixtures (one CI runner, emulated link).
Ends "ready to merge: branch, commit" or blockers with FIX rows appended.

## Resume

2026-12-23 19:59 UTC: 2026-12-23 20:30 UTC: test passes; mutant None fails it (and the telemetry test); mutant without min_rtt.is_zero() survives both tests (the page says no unit test; the trace's pacing 23.53 Mbit/s = 8 x 240000 B / 81.6 ms shows the clause). Rows recomputed (/tmp/claude-0/rvs/chk.py, chk2.py): T1-T6, P2, bytes, late hold; T2 default counted range is 0.388-0.663 not -0.660. Page pushed before run (ad291e2c1 ancestor of run head 129a5468b), protocol unchanged after. Next: gate --quick --no-browser in /tmp/claude-0/rv, findings, done.
2026-12-23 19:51 UTC: 2026-12-23 20:05 UTC: diff read; the patch's cause confirmed in quinn-proto 0.11.19 bbr/mod.rs (is_min_rtt_expired unwrap_or(true) at 213-219). Next: build in /tmp/claude-0/rv (worktree at ddf96f1a1), run the test, redo mutants (None back; is_zero clause dropped), then recompute the rows.
2026-12-23 19:50 UTC: claimed. Next: the brief.

## Result

Done 2026-12-23, blind. No blocker. Ready to merge: claude/native-new-connection-transfer, ddf96f1a1 (PR 775, into claude/native-first-version-trial); not merged.
Cause confirmed by source: quinn-proto 0.11.19 (still crates.io's newest) bbr/mod.rs reads an unset ProbeRtt stamp as expired, so every new BBR enters ProbeRtt at its first ack batch; the draft-02 BBROnInit and quiche's bbr_sender.cc quotes hold verbatim.
Fix: one three-line patch, no flag; no simpler form (the clock alone leaves min RTT zero for 10 s).
Tests rerun: series-server 164/170 (telemetry), server-telemetry 33, the patch applies. Mutant 1 (fix undone) fails both tests; mutant 2 (the min_rtt.is_zero() clause dropped) survives both (m1; the trace's start-up pacing 8 x 240 000 B / 81.59 ms shows the clause working).
Page §6 at ad291e2c1 before run 51415129292 (head 129a5468b), protocol unchanged after. Rows recomputed independently: 216 runs, 0 misses; T1, T2, T3, T5, T6 hold; T4 refuted for make-before-break as written; P2 -0.142 to -0.132 s in band 12/12; bytes 1.073-1.079x and 1.007-1.011x.
Fixtures: one ubuntu-24.04 runner, emulated R 80 ms, 20 Mbit/s, no loss, 593 KiB frames; no phone time; B-cells and W-early not rerun.
Minors m1-m6 (a test for the is_zero clause; T2's 0.663 not 0.660; design.md Open 2's 0.10 vs 0.06; T4's traced median 0.068 unstated; the browser claim unlabelled theory; srtt 227.6 not 217 ms) for the gathering row: docs/queue/NATIVE-NEW-CONNECTION-TRANSFER-FIX-REVIEW/findings.md.
Gate whole not runnable here (no WASM client build); its parts above, comment budget, links (3 pre-existing), line doc 11 202 bytes.
Owner: the fix is right and small; it changes the product server's BBR for every client, browser included (by source, not measured for the browser).
