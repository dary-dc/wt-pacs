state: done
started: 2026-12-22 14:53 UTC
heartbeat: 2026-12-22 15:49 UTC
by: meR4dejB
outputs: claude/http3-switch-emulated, d54e77984, PR 628

## Plan

Decides: does a page's HTTP/3 `fetch` in progress survive a Wi-Fi switch each way on Chromium for Android, against a
server that accepts a moved connection. No: HTTP/3's phone cell closes. Yes: it stays, in its smallest form.
1. Chromium's source at the snapshot's revision: which sessions migrate, on which signal, behind which flags/defaults.
2. The server: the product has no HTTP/3 `GET` path (wtransport refuses a non-CONNECT request), so a lab-only binary on
   the workspace's patched quinn with `migration(true)` as series-server sets it, serving one slow body (60 x 100 KB, 1 a
   second) and logging each connection's peer address every 200 ms. Its page says what it lacks.
3. The page fetches it beside the WebTransport fill in the same round (Chromium told QUIC for that origin and the
   test certificate's key by flags). 20 rounds, Wi-Fi off at 8 s, on at 20 s, `mobile_data_always_on` 0.
4. Page pre-registered and pushed before the first counted run; CI workflow on this branch only; rows committed.
Checked by: per switch, the fetch's bytes after it, its end (complete or error), the server's address change.

## Resume

2026-12-22 15:47 UTC: Run 51090661680 green; rows and the verdict's fix at 2a1357ceb: HTTP/3 fetch carried 20/20 each way, one server-side move per switch. Next: results on the page, design line, line doc, draft PR into claude/emulator-data-off, ledger done.
2026-12-22 15:35 UTC: Run 51090661680 at 72d573d11 still in its cell (from 15:11, ~35 min). Next: rows into docs/transport/evidence/http3-switch/2026-12-22/, results, design line, line doc, draft PR into claude/emulator-data-off, ledger done.
2026-12-22 15:16 UTC: Run 51090661680 at 72d573d11: the cell running since 15:11 (20 rounds, ~35 min). Gate log on ledger 0797c8854: stops at the WASM prerequisite, as before; lab tests OK. Next: rows into docs/transport/evidence/http3-switch/2026-12-22/, results, design line, line doc, draft PR into claude/emulator-data-off, ledger done.
2026-12-22 15:05 UTC: Page pre-registered at 5a014bb48; workflow 72d573d11 pushed, run 51090661680 (android-emulator-http3, artifact http3-switch, ~45 min). Next: wait (gh api repos/dary-dc/wt-pacs/actions/runs/51090661680), download artifact into docs/transport/evidence/http3-switch/2026-12-22/, results on the page, transport design line, line doc, draft PR into claude/emulator-data-off, ledger done.
2026-12-22 15:03 UTC: Tools at 3bf12f86a on claude/http3-switch-emulated (lab/http3-get, page fetch beside the fill, h3_verdict + tests, mutants caught; local Chromium smoke passed). Next: pre-register docs/transport/evidence/http3-switch.md, push, then the workflow android-emulator-http3.yml.
2026-12-22 14:53 UTC: claimed. Next: the brief.

## Result

Done. The HTTP/3 `fetch` survived every switch. Page `docs/transport/evidence/http3-switch.md`, pre-registered at 5a014bb48. Run 51090661680 at 72d573d11, 20 rounds, none void. Rows are in `http3-switch/2026-12-22/`.
Chromium's source (*theory*, c3980b7950b4): pooled HTTP sessions migrate on Android by default (`kMigrateSessionsOnNetworkChangeV2`). They migrate at once when the network is lost and probe-then-move when a network becomes default. Only sessions with an active request stream migrate, and only when the server does not disable migration. WebTransport's own session never migrates.
Server: `lab/http3-get`, a lab stand-in (h3 over the workspace's quinn, `migration(true)`). The product has no HTTP/3 `GET` path.
Result (*measured*, behaviour only): the fetch carried 20 of 20 switches each way, and the server saw one move per switch. Every body arrived whole. WebTransport beside it died at every Wi-Fi drop.
Not as predicted: the cellular network never went down. A background app's cellular request kept it up while `mobile_data_always_on` read 0. So a drop with no alternate network up yet (Chromium's 10 s wait) was not exercised, and WebTransport was `kept` at every return.
The reading tool was corrected after the run. Chromium reused one connection over 19 rounds. No outcome changed, and the page shows both readings.
A second run (51100456294), started by the rows' push, was cancelled in setup and is not counted.
Fixtures: one ubuntu-24.04 runner, android-36 x86_64 emulator NAT, Chromium 162 snapshot 1779747. No time here is a phone's.
Gate: in this container it stops at the WASM prerequisite. Lab tests and the comment budget pass. The log is on the ledger.
Outputs: claude/http3-switch-emulated at d54e77984, draft PR 628 into claude/emulator-data-off. HTTP3-SWITCH-EMULATED-REVIEW is next.
For the owner: on the Android emulator, a download over HTTP/3 kept going through 40 of 40 Wi-Fi drops and returns. The browser moved the connection itself. The WebTransport session beside it died at every drop. So HTTP/3 has a real advantage at a switch and is worth one phone cell. The one thing untested: a drop while mobile data is not yet connected.
Owner decision: whether HTTP/3's phone cell goes into the next phone sitting.
