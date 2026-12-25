state: done
started: 2026-12-25 05:43 UTC
heartbeat: 2026-12-25 06:40 UTC
by: v8cVmgy1
outputs: claude/redial-on-network-return b93e4618e, PR #869; claude/redial-on-network-return-webview 48921a6f4 (dry run 51734662226)

## Resume

2026-12-25 06:30 UTC: dry run 51734662226 in its cell step; then rows, §5 result, design line, line doc, PR
2026-12-25 06:10 UTC: dry run 51734662226 on claude/redial-on-network-return-webview 48921a6f4 running; then rows, §5 result, design line, line doc, PR
2026-12-25 06:00 UTC: gate: its prerequisites step stops on the missing WASM build (no wasm-pack here, not installed); comment budget and the three client/transport tests pass; dry run 51734662226 running
2026-12-25 05:49 UTC: wake cee041b4f + §5 2fcd8b7b5 on claude/redial-on-network-return; dry run on claude/redial-on-network-return-webview 48921a6f4 (webview cell + the wake only, new workflow android-emulator-webview-redial-wake.yml); next: read its run, commit rows, PR
2026-12-25 05:46 UTC: the wake and its test pushed on claude/redial-on-network-return cee041b4f, 4 mutants fail it; next: docs §5, then the web view dry run on a branch holding both
2026-12-25 05:43 UTC: claimed. Next: the brief.

## Result

Done. The wait after a refused first dial or re-dial now also ends at a `change` or `online` that reaches a network (`networkChanged()`'s test: a new type, not `none`; every event where there is no type), plan (1); tries counted as before, no flag. `claude/redial-on-network-return` `b93e4618e`, draft PR #869 into `claude/release-v0`.
Test (`downloader.test.mjs`, fake transport, stand-in `navigator.connection`): a refused dial, `none` at 20 ms wakes nothing, `cellular` at 100 ms; the next dial within 50 ms of it, first dial and re-dial, `redialMs` 2000. Four mutants fail it (wake dropped; `none` counted; each bare sleep).
Rerun (*measured*, behaviour, the emulator's): run 51734662226 on `claude/redial-on-network-return-webview` `48921a6f4` (the web view cell's branch plus the wake alone, its workflow copied under a new name), prediction pushed first at `2fcd8b7b5`. Wait added at the Wi-Fi loss: `built` 208–290 ms, `change=redial` 0–249, `change=recycle` 188–253, against 1058–1138 ms in dry run 5; 8 of 8 rounds each; the fill still shorter in 7 of 8, median −201 ms (was −1123). Fixtures: one GitHub Linux runner's Android 36 emulator, WebView 162.0.8232.0, the app shell probe, 8 rounds × 4 arms; no time here is a phone's. Rows: `docs/transport/evidence/frames-over-http3/2026-12-25-webview-redial-wake/`; verdict in `redial-after-a-drop.md` §5.
Nothing else to do: one return in `change=redial` added 407 ms (one round, unexplained, the review rereads it); a typeless `change` (desktop Chromium) now also ends the wait, which can spend tries sooner while the network is down (*theory*, not measured; tries unchanged).
Gate: `scripts/gate.sh --quick` stops at its prerequisites (no `wasm-pack` here, not installed); comment budget, line-doc sizes and the three `client/transport` tests pass. CI did not run.
For the owner: when Wi-Fi drops, the viewer used to wait a full second before trying again even though the phone was on cellular a tenth of a second later. Now the phone's own "new network" signal ends that wait. On the emulator the extra pause at a Wi-Fi loss went from about 1.1 s to about 0.2 s.
