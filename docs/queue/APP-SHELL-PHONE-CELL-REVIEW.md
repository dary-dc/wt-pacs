state: started
started: 2026-12-24 23:49 UTC
heartbeat: 2026-12-24 23:52 UTC
by: t4SvrwHn
outputs: (none yet)

## Plan
Decided: whether PR 844 (`claude/app-shell-phone-cell` fa97dcebe) is ready to merge into `claude/release-v0`.
1. First, every step where the phone's run would differ from the protocol as pushed: diff each §On a phone against its protocol
   (viewer-in-app-shell.md A1, client-cost-emulated.md A3, decoders-in-app-shell.md A4 WebView arm), and against run.sh/serve.sh/the bench.
2. Pre-registration pushed before any counted run (commit order); A3's decision table as PHONE-PLAN-NATIVE-FIX amended (kill refutes,
   2.5x refutes, 2.12x stands); A5 cell present or its row appended.
3. Dry-run rows: are they what the pages say, recomputed from the artifact rows.
4. Code: costs.py tests rerun, mutants redone; nothing outside the brief changed (release-v0 diff); workflow per CI machines rule.
5. CI gate read on the branch. End: "ready to merge: branch, commit" or blockers with -FIX and -FIX-REVIEW appended.

## Resume

2026-12-24 23:52 UTC: B1 (A5 absent), B2 (other apps' WebView pids in the kept arm) drafted in findings.md; next: mutants of costs.py/bench_read.py, CI read, then fix rows
2026-12-24 23:49 UTC: claimed. Next: the brief.

## Result
