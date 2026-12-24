state: done
started: 2026-12-24 23:49 UTC
heartbeat: 2026-12-24 23:55 UTC
by: t4SvrwHn
outputs: claude/work-ledger 2f13565ae, docs/queue/APP-SHELL-PHONE-CELL-REVIEW/findings.md; PR 844 reviewed, not merged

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

Done 2026-12-24: PR 844 (`claude/app-shell-phone-cell` fa97dcebe) reviewed blind: two blockers, not ready to merge. Findings: `docs/queue/APP-SHELL-PHONE-CELL-REVIEW/findings.md`.
B1: §A5 (the page's WebSocket with the server's UDP dropped), added to the brief 12-24 21:20, is not built anywhere on the branch.
B2: the page kept's memory, processor and kill rule take every `com.google.android.webview…` process, other apps' renderers included. Measured on the branch's own emulator rows: processes alive before the shell started are 7.4 % of the dry run's dbts_a1 peak and 3.5–4.1 % of every counted emulator round. On a phone (theory) other apps' renderers add more, and the system ending one of them would count as the page kept killed, the refuting outcome.
M1: the commands serve frames from the laptop, where the corrected plan (21:05) and the brief say the lab host. M2: A3's table is not the plan's (2.97 × against 2.5 ×, a processor bound the plan rules out, two outcomes for one result).
m1–m3: one costs.py mutant and three bench_read.py mutants survive; bench_read's gap rule is not the page's; no gate was run (wasm-pack absent, as for the row). The merge onto release-v0 2b7610d05 is clean, and no code changed after the dry run's commit.
Appended: APP-SHELL-PHONE-CELL-FIX (needs nothing) and its review.
Fixtures: one x86_64 Android 16 userdebug emulator, WebViews 133 and 162, Chrome 133, one round, demo DBT series; no phone was used.
In plain words: the kit for the phone evening is nearly right, but two things must be fixed first. The test of the page on a network that blocks UDP was asked for and never built. And the memory count for "our page inside an app" also adds up web pages that other apps keep open. That makes our app look heavier than it is, and it could turn another app being closed by the phone into "the phone killed our app". Both are fixed on the branch before the phone evening.
Owner decisions: none new (the row's two stay: Chrome Beta for B; UDP 4434–4435 open on the laptop).
