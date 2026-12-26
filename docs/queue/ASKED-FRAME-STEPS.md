state: started
started: 2026-12-26 01:25 UTC
heartbeat: 2026-12-26 05:13 UTC
by: u9uc6tBe
outputs: claude/ring-fewer-notices 65d4c3f40, PR 940

## Resume

2026-12-26 05:13 UTC: protocol under bbr-bound, run 51896160970 at 65d4c3f40 running (android since 04:33); next: its results
2026-12-26 04:43 UTC: protocol under bbr-bound, run 51896160970 at 65d4c3f40 running; next: its results (S1-S4), verdicts, line doc, fix rows, done
2026-12-26 04:23 UTC: counted run 1 (51887324138) written f0deb5959: bbr-bound A/B 43.6->14.3 ms; now protocol under bbr-bound, run 51896160970 at 65d4c3f40; next: its results (S1-S4) in asked-frame-steps.md and ring-fewer-notices.md rerun 3, verdicts corrected, line doc, fix rows, done
2026-12-26 04:00 UTC: counted run 51887324138 at e64877a19 still running (android since 03:12); next: results
2026-12-26 03:30 UTC: counted run 51887324138 at e64877a19, android job since 03:12 (protocol + A/B bbr vs bbr-bound); gate.sh cannot run here (WASM client not built: wasm-pack absent); next: results
2026-12-26 03:20 UTC: counted run 51887324138 at e64877a19 running (protocol + A/B bbr vs bbr-bound); gate.sh cannot run here (WASM client not built: wasm-pack absent); next: results
2026-12-26 02:59 UTC: setup run 3 written (bbr-bound halves loss and steps, one round); counted run started at e64877a19: protocol as written + A/B bbr vs bbr-bound 5 rounds; next: download, losses.py on out and out/congestion, read.py verdict, write Results/Verdict on both pages
2026-12-26 02:29 UTC: setup run 2 written: GRO off leaves the steps, reverted; now setup run 3 (A/B server bbr vs bbr-bound, port) on 7ac000a97; then counted run (push without [setup])
2026-12-26 01:59 UTC: setup run 1 written (12d9915d1): every loss a socket drop, Rust clients 23 packets a drop (GRO), Chromium 1; change GRO off + A/B pushed; next: setup run 2 on the new commit, then counted run (push without [setup])
2026-12-26 01:45 UTC: 77ae2ac99: setup run 51878189783 android job running (kit built with telemetry); next: download artifact ring-fewer-notices-android, losses.py + stamps.py, write Setup run 1 in docs/native/evidence/asked-frame-steps.md
2026-12-26 01:34 UTC: 77ae2ac99 on claude/ring-fewer-notices: counts per ask (server path samples, carrier SO_MEMINFO at each stamp, device /proc/net/udp drops), losses.py, docs/native/evidence/asked-frame-steps.md pre-registered; setup run of ring-fewer-notices.yml running; next: download its artifact (gh api actions/runs?head_sha=77ae2ac99), run losses.py and stamps.py, write Setup run 1, then the change
2026-12-26 01:25 UTC: claimed. Next: the brief.

## Result
