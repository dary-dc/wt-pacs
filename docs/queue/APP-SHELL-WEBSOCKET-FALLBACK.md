state: done
started: 2026-12-25 02:43 UTC
heartbeat: 2026-12-25 05:35 UTC
by: qFyHmAjT
outputs: claude/app-shell-phone-cell c64f148ca, PR 844

## Resume

2026-12-25 05:07 UTC: waiting run 51725595071 at 1c68c3048; then download dry-run, out/udp-* to docs/native/evidence/viewer-in-app-shell/fallback-51725595071-1c68c3048/, result, ledger done
2026-12-25 04:36 UTC: 1c68c3048: run 2 committed (WebTransport reached the server, certificate hash mismatch: kit's APK names a build-time cert); fix CERT=kit/fallback-cert pushed; waiting run 51725595071; then download dry-run, out/udp-* to docs/native/evidence/viewer-in-app-shell/fallback-51725595071-1c68c3048/, result, ledger done
2026-12-25 04:23 UTC: waiting rerun 51720059534 at ea09aeea6 (A5 step running); then download dry-run, out/udp-* to docs/native/evidence/viewer-in-app-shell/fallback-51720059534-ea09aeea6/, read datagrams.txt and server.out
2026-12-25 03:52 UTC: ea09aeea6: first run 51713146988 committed: 10/10 exact over the WebSocket with and without the rule; WebTransport never used with no rule; void rule now reads server.out; waiting rerun (51720059534 ea09aeea6 in_progress); then download dry-run, out/udp-* to docs/native/evidence/viewer-in-app-shell/fallback-RUN-SHA/, read datagrams.txt and server.out
2026-12-25 03:43 UTC: run 51713146988: A5 fallback step completed (success); job still running (cost dry runs), its log and artifact at the job's end; then gh run download 51713146988 -n dry-run, out/udp-* into docs/native/evidence/viewer-in-app-shell/fallback-51713146988-bcfcb8866/
2026-12-25 03:29 UTC: waiting run 51713146988 at bcfcb8866 (android job at Compose's build); then gh run download 51713146988 -n dry-run, out/udp-* into docs/native/evidence/viewer-in-app-shell/fallback-51713146988-bcfcb8866/, result in §The fallback form
2026-12-25 02:58 UTC: run 51712172409 cancelled by another row's push (bcfcb8866, which holds 54d92e3af); now waiting run 51713146988 at bcfcb8866; then gh run download 51713146988 -n dry-run, out/udp-* into docs/native/evidence/viewer-in-app-shell/fallback-51713146988-bcfcb8866/, result in §The fallback form
2026-12-25 02:54 UTC: 19a140392: line doc updated, merge onto release-v0 clean, line docs within size; waiting run 51712172409 (app-shell-phone-cell.yml at 54d92e3af); then gh run download 51712172409 -n dry-run, copy out/udp-* to docs/native/evidence/viewer-in-app-shell/fallback-51712172409-54d92e3af/, write the result in §The fallback form
2026-12-25 02:51 UTC: d1d493122: §The fallback form written (read, theory); gate cannot run here (wasm-pack missing: the WASM client unbuilt), CI's to read; next: wait run 51712172409 (app-shell-phone-cell.yml at 54d92e3af), copy out/udp-passing and out/udp-dropped into docs/native/evidence/viewer-in-app-shell/fallback-RUN-54d92e3af/, write the result
2026-12-25 02:49 UTC: 54d92e3af on claude/app-shell-phone-cell: the fallback form (serve.sh LINK=fallback, CSP from the transport file, udp_dropped.sh DROP=0|1, workflow runs both); next: read run of app-shell-phone-cell.yml at 54d92e3af (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/app-shell-phone-cell), write §The fallback form in docs/native/evidence/viewer-in-app-shell.md, gate
2026-12-25 02:43 UTC: claimed. Next: the brief.

## Result

Done. The fallback form `LINK=fallback` is on `claude/app-shell-phone-cell` (PR 844, draft): `serve.sh` gives the page the product's `ts` client with `wt_url` and `ws_url` pointing at the server itself, and starts the server with `--websocket` and the shell's origin. The shell adds those two origins to its `connect-src` for that form only. `udp_dropped.sh` runs the form with the rule (`DROP=1`) and without it (`DROP=0`). The check's result now carries `overWebSocket`.
Read in Chromium's source at main (164ed35e6dc1): a `wss:` certificate error reaches WebView's `onReceivedSslError`, the same as a page load does. The emulator confirms it: SslError 3 was accepted on every visit.
Measured, behaviour only: run 51725595071 at 1c68c3048, the emulator with WebView 133, series dbts_a1 (56 frames), 5 first visits per arm. No rule: WebTransport 5 of 5, 5 QUIC sessions. UDP 4433 dropped: the WebSocket 5 of 5, 0 QUIC sessions (not void). All 56 frames exact in every visit.
Two lab defects were found and fixed on the way:
- The void rule read `server.log`, which is always empty because the server logs to stdout. The 12-25 dry run's "not void" is corrected in place.
- The kit's APK named the hash of a certificate made at kit build, so WebTransport was refused. The kit now carries that certificate (`CERT=`).
Verdict: A5 can be sat as a test of the decision page's §5 claim in this form. On a phone, the APK must be built at the sitting with `SERVER_HOST` set to the laptop's Wi-Fi address.
Gate not run here: wasm-pack is absent, so the WASM client is unbuilt. No CI gate ran on PR 844.
In plain words: inside the app, the viewer now uses WebTransport when the network allows UDP and switches to its own WebSocket when it doesn't. Every image arrived intact both ways on the emulator. The phone test can now go ahead.
