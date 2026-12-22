state: done
started: 2026-12-22 13:14 UTC
heartbeat: 2026-12-22 14:48 UTC
by: sK8D2UMr
outputs: claude/emulator-data-off, 5630adad8, PR 626

## Resume

2026-12-22 14:47 UTC: Switch-order rows at f001d4e78 (run 51073353299). Next: results in docs/transport/evidence/switch-event-order.md, line doc, draft PR into claude/emulator-pilot, ledger done.
2026-12-22 14:36 UTC: Switch-order run 51073353299 at e696a266c: the cell running since 14:37 (40 rounds, ~57 min). Next: rows into docs/transport/evidence/switch-event-order/2026-12-22/, results, line doc, draft PR into claude/emulator-pilot, ledger done.
2026-12-22 14:16 UTC: Switch-order run 51073353299 at e696a266c still in progress (started ~14:25). Next: rows into docs/transport/evidence/switch-event-order/2026-12-22/, results, line doc, draft PR into claude/emulator-pilot, ledger done.
2026-12-22 13:57 UTC: Switch-order run 51073353299 at e696a266c in progress (~65 min from 14:25). Gate log on ledger 3674c76a5: stops at the WASM prerequisite (no wasm-pack/target here; not installed per procedure); lab tests OK. Next: rows into docs/transport/evidence/switch-event-order/2026-12-22/, results, line doc, draft PR into claude/emulator-pilot, ledger done.
2026-12-22 13:46 UTC: Data-off passed (page 6bf6c6e60). Switch-order study: page 49a1aaa04 pre-registered, workflow e696a266c pushed (run of android-emulator-data-off.yml, artifact switch-event-order, ~65 min). Next: wait for the run, rows into docs/transport/evidence/switch-event-order/2026-12-22/, results, line doc, draft PR into claude/emulator-pilot, ledger done.
2026-12-22 13:41 UTC: Run 51066923732 passed: 10/10 each way died, one re-dial each; rows at 51437dd48. Next: results section on the page, then EMULATOR-SWITCH-ORDER's questions on this branch per brief (check its status first).
2026-12-22 13:26 UTC: Run 51066923732 (android-emulator-data-off at e81f54200) in progress; next: on completion download artifact emulator-data-off into docs/transport/evidence/emulator-network-switch/2026-12-22-data-off/, results section, line doc, draft PR, ledger done.
2026-12-22 13:15 UTC: Page pre-registered at 8a6ee9b45 (wording 226ba3bda); code+workflow e81f54200 pushed to claude/emulator-data-off, run of android-emulator-data-off.yml started. Next: wait for the run (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/emulator-data-off), download artifact emulator-data-off into docs/transport/evidence/emulator-network-switch/2026-12-22-data-off/, results section, line doc, draft PR, ledger done.
2026-12-22 13:14 UTC: claimed. Next: the brief.

## Result

Done. The emulator passes with `mobile_data_always_on` at 0. Page pre-registered at 8a6ee9b45; run 51066923732 at e81f54200. In 10 of 10 rounds each way the session `died` with one re-dial. At Wi-Fi's return the death came when the cellular network was torn down at the end of its linger, about 30 s by source (*measured*, order only). Page `docs/transport/evidence/emulator-network-switch.md`; rows `.../2026-12-22-data-off/`.
Per the brief, EMULATOR-SWITCH-ORDER's questions then ran on this branch. Page `docs/transport/evidence/switch-event-order.md`, pre-registered at 49a1aaa04; run 51073353299 at e696a266c; arms `built` and `built&change=recycle`, 20 rounds by seed 20261222; rows `switch-event-order/2026-12-22/`.
(1) `change` came before `closed` in 20 of 20 switches each way. No `online` came in 80 switches.
(2) Not shown as pre-registered: 17 of 20. In 3 rounds a `change` still naming cellular started the dial over cellular. Dialling on the `change` that names wifi left over Wi-Fi while the old session answered in 20 of 20 (*derived*, not pre-registered).
(3) Not run: it needs an HTTP/3 server that accepts a moved connection. Owed to its own row.
Also seen: one `built` return of 20 was not closed, because the cellular network outlived the round. A run before round 0 (51073121544) was cancelled.
Fixtures: one ubuntu-24.04 runner, android-36 x86_64, Chromium 162 from a snapshot builder, emulator NAT. Behaviour only: no time from the emulator is a phone's.
Gate: in this container it stops at the WASM prerequisite (wasm-pack and the wasm target are not installed). Lab tests and the comment budget pass. CI's gate does not run on this branch. Gate log: docs/queue/EMULATOR-DATA-OFF/gate.log.
Outputs: claude/emulator-data-off at 5630adad8, draft PR 626 into claude/emulator-pilot. EMULATOR-DATA-OFF-REVIEW is next.
For the owner: the Android emulator now behaves like your phone when Wi-Fi drops and returns, once "mobile data always active" is off. On it, the page always heard "network changed" before its connection broke. Reconnecting early on Wi-Fi's return works only if the page waits for the notice that names Wi-Fi.
Owner decision: whether question 3 (HTTP/3 downloads across a switch) gets its own row with its own test server.
