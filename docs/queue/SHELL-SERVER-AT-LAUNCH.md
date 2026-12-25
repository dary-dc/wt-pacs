state: done
started: 2026-12-25 14:49 UTC
heartbeat: 2026-12-25 15:56 UTC
by: JZAi2tgs
outputs: claude/app-shell-phone-cell, 4eab079c3, PR 844

## Resume

2026-12-25 15:56 UTC: Results pushed (run 51802860263, all as predicted). Next: plan page A5 correction on work-ledger, line doc app.md, line-doc size check, result, done.
2026-12-25 15:24 UTC: Waiting on run 51802860263 (android job building). Pushed: 1e233139e code, 2a2d77125 design. CI gate does not run on PRs into claude/release-v0; local gate stops at wasm-pack (not installed).
2026-12-25 15:05 UTC: Waiting on run 51802860263 (in progress). Pushed: 1e233139e code, 2a2d77125 design. Next as before.
2026-12-25 14:55 UTC: Code 1e233139e, design+predictions 2a2d77125 pushed. Waiting on run 51802860263 (app-shell-phone-cell.yml). Next: read its A5 step + dry-run artifact, commit rows under docs/native/evidence/viewer-in-app-shell/launch-<run>-1e233139e/, write results, correct plan page A5 on work-ledger, line doc app.md.
2026-12-25 14:54 UTC: Code pushed 1e233139e on claude/app-shell-phone-cell (PR 844). gate.sh cannot run here: wasm-pack missing (not installed, per procedure); CI's gate on PR 844 is read instead. Next: read run of app-shell-phone-cell.yml at 1e233139e (gh api repos/dary-dc/wt-pacs/actions/workflows/app-shell-phone-cell.yml/runs), then evidence + plan page corrections.
2026-12-25 14:51 UTC: Read: brief, procedure, lab/viewer-shell. Next: code on claude/app-shell-phone-cell (transport extra in MainActivity/AssetServer, run.sh passes it, TRANSPORT= knob, WT_PORT silent-port arm in udp_dropped.sh, tool check, CERT= removed, CI kit baked 192.0.2.1), push, read CI run.
2026-12-25 14:49 UTC: claimed. Next: the brief.

## Result

Done. `claude/app-shell-phone-cell` 4eab079c3 (code 1e233139e), PR 844, draft. Lab code only.
The shell takes its server's whole transport file as an optional launch extra and AssetServer serves it in place of its own copy; run.sh passes serve.sh's file (TRANSPORT= another, or none). The quoting through adb's two shells survives. serve.sh's CERT= and the kit's certificate are gone; the kit's fallback APK is baked with 192.0.2.1, an address that serves nobody.
udp_dropped.sh: DROP=port, the default, meets WebTransport with a bound, silent UDP 4434 and needs no sudo. DROP=rule is the firewall rule. Its first line names any missing tool. The server binary is the laptop's own build, not the kit's.
Dry run 51802860263 on the emulator (WebView 133, dbts_a1, first visits; behaviour only, measured): with the extra, 5 of 5 exact over WebTransport; rule, 5 of 5 exact over the WebSocket; silent port, the same; 0 QUIC sessions when dropped or silent. The checks: no extra, 0 of 1; a zero hash, over the WebSocket.
The rule and the port agree, so the sitting uses the port and the rule stays for CI. Corrected in place: viewer-in-app-shell.md §A network that drops UDP, its commands, §The cost on a phone, and A5 on the plan page.
Kit artifact `phone-kit` of run 51802860263, digest sha256:484ee99ea1883b4c06aa771c806d6e47e69bf01615e845005c8eeedb9b6f235a, expires 2027-03-25; fallback APK 8a37588a…
Gate not run: no wasm-pack here, and CI's gate does not run on PRs into claude/release-v0. Not checked: a kit older than two days; a real laptop with no SDK (the review row's).
In plain words: the phone test A5 now runs from the CI-built app. The app is told its server each time it starts, so the laptop needs no Android build tools and no sudo.
