state: done
started: 2026-12-23 21:25 UTC
heartbeat: 2026-12-23 23:29 UTC
by: 8JFN5gFB
outputs: claude/ws-tunnel-dead-reader a17b37ca1, PR 781; claude/ws-tunnel-dead-reader-run e33aee614

## Resume

2026-12-23 23:28 UTC: fix branch ec508b7ed (keepalive only, docs moved); next: gate --quick --brief, scratch merge onto release-v0 line-doc size step, draft PR, done
2026-12-23 23:27 UTC: run 51446986333 done; rows + §7.T at e33aee614 (keepalive alone is the fix, send_timeout withdrawn); next: fix branch drops send_timeout, deploy README + WIRE.md + line doc, gate, draft PR
2026-12-23 23:04 UTC: 23:04 counted run 51446986333 still running (~66 min of visits so far); next as before
2026-12-23 22:44 UTC: 22:44 counted run 51446986333 still running; next as before
2026-12-23 22:16 UTC: 22:16 counted run 51446986333 still running (visits started ~21:58); next as before
2026-12-23 21:56 UTC: counted run 51446986333 (0148c6274) running; run 51447327151 (a summary push) cancelled; any later push to the run branch sets plan.json mode off in the same commit; next: rows -> rows/tunnel/, §7 section, fix branch docs
2026-12-23 21:53 UTC: smoke green (51443179584, rows/smoke/tunnel-smoke-clean.jsonl: WS-nginx idle-vanished held 16/16 at 180 s, mid-fill back at 30 s by the server's user timeout; keepalive forms back at 11 s); counted run 51446986333 on 0148c6274 (page 92f46476b), ~110 min; next: download artifact 'rows tunnel clean' -> rows/tunnel/, summary, §7 dated section, then fix branch docs
2026-12-23 21:45 UTC: smoke run 51443179584: build green, visits job running (~17 min); next as before
2026-12-23 21:33 UTC: §A5 pre-registered at b7ac9e8f1; smoke run 51443179584 (workflow ws-tunnel-dead-reader, b0353c763, one round); next: on green, plan.json mode tunnel (page b7ac9e8f1), then rows -> lab/load-by-transport/rows/tunnel/, §7 dated section
2026-12-23 21:32 UTC: fix claude/ws-tunnel-dead-reader 96e2659ba (keepalive on 443, send_timeout 30s); run branch claude/ws-tunnel-dead-reader-run 270b5f361 (tunnel order, workflow off); next: §A5 pre-registration, then plan.json tunnel-smoke
2026-12-23 21:26 UTC: claimed 21:26; reading claude/ws-dead-reader-run's lab/load-by-transport (vanished cell) and deploy/nginx to put nginx between router and server; next: §A5 pre-registration on a run branch
2026-12-23 21:25 UTC: claimed. Next: the brief.

## Result

Done. **Measured** (CI run 51446986333: one `ubuntu-24.04` runner, the clean emulated link, N = 16 headless Chrome, nginx 1.24.0 in the server's namespace with deploy/nginx's config, the server with #779, six interleaved rounds, rows in `lab/load-by-transport/rows/tunnel/`). Page §A5 was pre-registered at 92f46476b and the result is §7.T at e33aee614 on `claude/ws-tunnel-dead-reader-run`.
* The theory holds. Behind nginx as deployed, an idle reader who vanished kept all 16 places and nginx's tunnels past 180 s, in six rounds of six. nginx's source arms no timer that reads the reader's side, and the function's text is the same in 1.24.0 through 1.30.0.
* Mid-fill, the place came back at 30.4–30.5 s with no nginx change: the server's own #779 user timeout fires once nginx stops reading. nginx's tunnel closes at its 60 s send_timeout.
* Fix: keep-alive on the 443 listener alone (`so_keepalive=20s:5s:2`). Places came back in 11.7–12.5 s idle and 30.4–30.6 s mid-fill, and every idle session survived. `send_timeout 30s` is withdrawn: it only shortened nginx's own hold of the tunnel. It removes nothing.
* It reaches every connection on 443, the page's too: one probe after each 20 s idle until nginx's 75 s keepalive_timeout (*theory*, not measured).
* Outputs: draft PR 781 (`claude/ws-tunnel-dead-reader` a17b37ca1 into `claude/release-v0`). It conflicts with #779 on one WIRE.md sentence; the PR says how to resolve it. The full gate is not run here (no wasm build in this container). Its runnable steps pass: gate.log.
In plain words: when the WebSocket goes through the web server, as it does in deployment, a reader whose phone drops off the network while idle kept their slot on the server for up to an hour. One setting on the web server makes it check silent connections every 20 s. With it, the slot is free in about 12 s, and readers still connected lose nothing. Readers lost mid-download were already freed in 30 s by the server fix in #779.
