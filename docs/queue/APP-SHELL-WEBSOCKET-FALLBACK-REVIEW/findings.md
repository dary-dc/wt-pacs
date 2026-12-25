# APP-SHELL-WEBSOCKET-FALLBACK-REVIEW: findings (2026-12-25)

Blind review (this session wrote none of the work) of APP-SHELL-WEBSOCKET-FALLBACK on `claude/app-shell-phone-cell` at
`c64f148ca` (PR 844): its commits `54d92e3af`, `d1d493122`, `19a140392`, `ea09aeea6`, `1c68c3048`, `493af6023`,
`c64f148ca`, against the parent `f76be0311` (`bcfcb8866`, `df544dc4a` are APP-SHELL-PHONE-CELL-FIX-2's, not read here).

## What was checked, and held

* **The form gives the claim's path and no other change** (*read*). `serve.sh` `LINK=fallback` writes `client ts`,
  `wt_url` and `ws_url` the server's own and starts the server with `--websocket --allow-origin http://127.0.0.1:47200`
  (`MainActivity.ORIGIN`); `client/viewer/head.js:44` hands the WebSocket fallback to `ts` alone, and
  `client/transport/downloader.js` `dialEither` falls over on an unreached WebTransport. `MainActivity.serverOrigins()`
  returns `""` for any client but `ts`, so every other form's CSP is byte-identical to before. `run.sh` treats
  `fallback` as `ws` (no change visit). `check-view.js` adds `overWebSocket` from `controller.client.stats()`, the call
  the same file already makes at line 98, so no other form's check can throw on it. `SHA256SUMS` by `find` is forced by
  the new `kit/fallback-cert/` folder. Nothing else in the product or lab changed.
* **The emulator's two runs, from their rows** (*recomputed*). Run 51725595071 at `1c68c3048` (CI `success`, its A5
  step `success`): `rows.jsonl`, `server.out` and `datagrams.txt` in
  `docs/native/evidence/viewer-in-app-shell/fallback-51725595071-1c68c3048/` are byte-identical to the run's `dry-run`
  artifact. No rule: 5 of 5 visits `n=56, exact=56, overWebSocket=false`, 5 `session path` lines at the server, 26 902
  datagrams to UDP 4433. Rule in place (`-A INPUT -p udp -m udp --dport 4433 -j DROP`, gone after): 5 of 5 `n=56,
  exact=56, overWebSocket=true`, 0 `session path` (not void), 5 `wss:` handshakes "CertificateUnknown" one a visit
  before the shell's `proceed()`, 5 WebSocket sessions with 56 reads each. The page's table reads the same.
* **The void rule now sees a QUIC session**: the no-rule arm is its positive control (5 counted from `server.out`; the
  earlier cells' `server.log` was empty, corrected in place on the page).
* Scope as the page states it: one emulator image, WebView 133, `dbts_a1` (56 frames), first visits, a host firewall
  drop; behaviour only, no time quoted.

## Blocker

**B1. The plan's A5 does not name the form** (the brief's step (4): "The plan's A5 names the form, in the same push as the
page"). `docs/queue/PHONE-PLAN-NATIVE/page.md` §A5 on `claude/work-ledger` (last changed at `d62c62aaf`, by another
row) still reads "*Form:* the shell as in A1" and "*Not checked:* whether the shell lets the page fall back at all ...
the build row says" — the form shown by this row to fail by construction. And the viewer page's own A5 command block
(`docs/native/evidence/viewer-in-app-shell.md` §A network that drops UDP, first `bash` block) still runs
`APK=kit/viewer-shell-dbts_a1.apk` and `sessions.py ... host-phone-ws/relay.log`: with `udp_dropped.sh` now defaulting to
`LINK=fallback`, that command serves the fallback form's server to the `ws` APK, whose page dials the relay and fails
as before (*read*, not run). A sitter following either document sits the old form. Fix row appended.

## Minor (none blocks)

* **m1.** The workflow's `DROP=0` call ends `|| true`: a failing no-rule arm leaves the step green; the rows still show it.
* **m2.** `udp-passing/rule.txt` holds the counting `ACCEPT` rule, not "no rule"; the page does not say why.
* **m3.** The kit's fallback certificate is made with `-days 2`: the kit's fallback APK cannot be re-run on an emulator
  two days after the kit's build (WebTransport refuses an expired certificate, *theory*). Unstated as a limit.
