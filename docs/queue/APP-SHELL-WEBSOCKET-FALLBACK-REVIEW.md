state: done
started: 2026-12-25 05:39 UTC
heartbeat: 2026-12-25 05:41 UTC
by: mvBm9U5C
outputs: claude/work-ledger b89be1f63 (findings, fix rows); reviewed claude/app-shell-phone-cell c64f148ca, PR 844

## Resume

2026-12-25 05:40 UTC: 05:55 UTC: read the form's diff f76be0311..c64f148ca, rows recomputed and matched to run 51725595071's artifact; finding: the plan's A5 (PHONE-PLAN-NATIVE/page.md) does not name the form (brief step 4), the page's A5 command block stale; next: findings.md, fix rows, done
2026-12-25 05:39 UTC: claimed. Next: the brief.

## Result

Done, not ready to merge: one blocker, fix row appended. Reviewed blind: `claude/app-shell-phone-cell` at `c64f148ca` (PR 844), the fallback row's seven commits against `f76be0311`.
Held (read): `LINK=fallback` gives the page the product's `ts` client with the server's own `wt_url` and `ws_url`, and the server runs with `--websocket`. The shell's CSP widens only for a `ts` client, so every other form's headers stay byte-identical. `overWebSocket` comes from `stats()`, which the check already called. Nothing else changed.
Held (recomputed): run 51725595071 at `1c68c3048` (CI success). The committed rows, `server.out` and `datagrams.txt` are byte-identical to the run's artifact. With no rule: 5 of 5 visits over WebTransport, 56 of 56 frames exact, 5 QUIC sessions. With UDP 4433 dropped: 5 of 5 over the WebSocket, 56 of 56 frames exact, 0 QUIC sessions (not void).
Fixtures: one emulator image, WebView 133, `dbts_a1` (56 frames), first visits, a firewall drop on the host. Behaviour only.
B1: the brief's step (4) was not done. The plan's A5 (`docs/queue/PHONE-PLAN-NATIVE/page.md`) still says "the shell as in A1". The page's first A5 command block still runs the `ws` APK, which is the form that fails. APP-SHELL-WEBSOCKET-FALLBACK-FIX and its review are appended to fix both. No code change is needed.
Minor findings m1 to m3 (`|| true` on the no-rule arm, `rule.txt`'s counting rule, the kit certificate's 2 days) are in `docs/queue/APP-SHELL-WEBSOCKET-FALLBACK-REVIEW/findings.md`.
In plain words: the new form works as claimed. On the emulator the viewer inside the app uses WebTransport when UDP is open and its own WebSocket when UDP is blocked, and every image arrives intact. But the phone plan still describes the old setup, which cannot fall back, so someone following it would test the wrong thing. A small documents-only fix is queued.
