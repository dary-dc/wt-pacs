state: done
started: 2026-12-23 08:03 UTC
heartbeat: 2026-12-23 09:26 UTC
by: RNZ13Rh8
outputs: claude/ws-controller 7cbe995d0, PR 724; claude/ws-controller-run bd137bdb5, PR 732

## Resume

2026-12-23 09:13 UTC: 2026-12-23 09:13 UTC: counted b1-40 jobs done, r1-40 running. Next: artifacts into lab/ws-controller/rows/counted, summary.md, §12 results
2026-12-23 08:46 UTC: 2026-12-23 08:46 UTC: counted run 51286339376 still running (4 jobs). Next: artifacts into lab/ws-controller/rows/counted, summary.md, §12 results, line docs, PR into claude/tcp-controllers
2026-12-23 08:26 UTC: 2026-12-23 08:26 UTC: smoke rows in at c3fd44dab (banner ws_congestion and ss read back bbr/cubic per arm; dials logged, silence closes at 3.0 s then 6.0 s); counted run 51286339376 running (b1-40, r1-40 x runs 1,2). Next: artifacts into lab/ws-controller/rows/counted, summary.py > summary.md, §12 results, design.md line, line docs, PR into claude/tcp-controllers
2026-12-23 08:19 UTC: 2026-12-23 08:19 UTC: draft PR 724 (claude/ws-controller into claude/release-v0); server tests default and telemetry green on e38b86461; ws-controller summary.py pushed (tested); smoke run 51283781013 running. Next: smoke rows checked, plan.json mode counted, counted rows, summary.md, §12 results, line doc
2026-12-23 08:12 UTC: 2026-12-23 08:12 UTC: run branch claude/ws-controller-run (from claude/tcp-controllers, server commit cherry-picked as f09e8705b): ws-dials.ts dial log, arms WS-host-cubic/'/WS-asked-cubic, check 1 socketCc (tested, mutated), page §12 at 299119a2c; smoke run 51283781013 running. Next: smoke rows, summary.py, counted (plan.json mode counted), PR into release-v0 for claude/ws-controller
2026-12-23 08:09 UTC: 2026-12-23 08:09 UTC: server change pushed on claude/ws-controller e38b86461 (listener TCP_CONGESTION, --ws-congestion bbr, banner ws_congestion=, 3 tests mutated; host-setup permits bbr: a container without CAP_NET_ADMIN is refused bbr otherwise, shown here). Next: gate; run branch claude/ws-controller-run from claude/tcp-controllers (rig is not on release-v0): server commit cherry-picked, dial log, page §12 pushed, runs on runners
2026-12-23 08:03 UTC: claimed. Next: the brief.

## Result

Done. Server change on `claude/ws-controller` `7cbe995d0`, draft PR 724 into `claude/release-v0`. The server sets `TCP_CONGESTION` on the WebSocket listener, which each accepted socket inherits. `--ws-congestion` defaults to `bbr`, the banner prints the value read back as `ws_congestion=`, and a refused name keeps the host's default with one WARN. 3 tests, each mutated; server tests green, default and telemetry.
Found: the deploy's container has no `CAP_NET_ADMIN`, and without it the kernel lets a process set only the names in `net.ipv4.tcp_allowed_congestion_control` (an unprivileged process got EPERM here). So `deploy/host-setup.sh` now loads `tcp_bbr` and adds `bbr` to that list. That changes no socket's default. Tested and mutated.
The run is on `claude/ws-controller-run` `bd137bdb5`, draft PR 732 into `claude/tcp-controllers`, because the rig is not on release-v0. It adds a dial log (`ws-dials.ts`). The page, tcp-controllers.md §12, was pushed at `299119a2c` before any run. Run 51286339376: 240 visits, none VOID. Fixtures: GitHub runners, 20 Mbit/s, 40 ms, forms r1-40 and b1-40, the server's namespace default `cubic`.
Measured: every product socket read `bbr`. With `cubic` asked, the fill was ×6.27–6.37 slower at r1-40 and ×2.79–2.82 slower at b1-40, `worse` in both runs. The A/A came out tie or not conclusive.
Re-dials at b1-40: 18 of 40 visits under `cubic`, 1 of 40 under `bbr`, none at r1-40. All 21 came after the downloader's 3 s silence rule closed a live socket. Each new handshake took a median 1.15 s.
In plain words: the WebSocket fallback no longer depends on the host's TCP setting. On a lossy link it now fills 3 to 6 times faster than on a stock host, and it rarely has to reconnect.
Owner: after merge, run `deploy/host-setup.sh` on the host again, then check that the banner shows `ws_congestion=bbr`. Proposed, not made: no change to the 3 s rule. If a host refuses `bbr`, a longer first silence for the WebSocket only is an option (not measured).
Gate: `--quick` stops at its prerequisites here because the WASM client isn't built, so I ran its steps that this change touches by hand.
