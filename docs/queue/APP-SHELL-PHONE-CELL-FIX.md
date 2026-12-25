state: done
started: 2026-12-25 00:02 UTC
heartbeat: 2026-12-25 02:34 UTC
by: PA7m4rfu
outputs: claude/app-shell-phone-cell f76be0311, PR 844

## Resume

2026-12-25 02:18 UTC: f76be0311: dry-run rerun rows + A5 emulator result; result written; waiting on gate 51708207319 at 31298a997, then done
2026-12-25 02:03 UTC: run 51691446433 still on its benches
2026-12-25 01:35 UTC: run 51691446433: A5 and both cost dry runs done, benches running; then download dry-run artifact
2026-12-25 01:06 UTC: gate 51695383631 green on 1c9d52fc2 (this branch onto release-v0); run 51691446433 at A5's step
2026-12-25 00:48 UTC: run 51691446433 android job at its dry-run steps; gate on claude/release-app-shell-phone-cell 1c9d52fc2 pending
2026-12-25 00:38 UTC: gate 51691853896 red on two backticked paths of another branch (one predates this row), fixed; merged tree 1c9d52fc2 pushed to claude/release-app-shell-phone-cell; waiting on its gate and run 51691446433's android job
2026-12-25 00:37 UTC: waiting on run 51691446433 and gate 51691853896
2026-12-25 00:12 UTC: waiting on run 51691446433 (series job) and gate 51691853896; nothing new pushed
2026-12-25 00:11 UTC: 9ae5ad959 line doc; a63cd5f80 (this branch merged onto release-v0) pushed to claude/release-app-shell-phone-cell for CI's gate; APP-SHELL-WEBSOCKET-FALLBACK + review appended (ledger ce9d8b665). Waiting on run 51691446433 and the gate; then fill dry-run sections, result, done
2026-12-25 00:09 UTC: a4fd4032a: B2 recompute (K÷C 1.90 × 1.71–2.05), M2 table (plan's 2.5 ×), A5 section (code: shell has no fallback); ledger 638cc5323: plan §A corrected to the laptop (M1). Waiting on run 51691446433 (dry run rerun + A5 on emulator); then fill PENDING in viewer-in-app-shell.md, dry-run sections, append fallback-shell row, line doc, done
2026-12-25 00:07 UTC: 491c1ff2a: A5 commands (udp_dropped.sh, run.sh VISITS=first) + A5 dry run step in app-shell-phone-cell.yml; CI run on it pending. Next: M2 table, M1 plan correction, B2 recompute on page; then read the run's dry-run artifact
2026-12-25 00:04 UTC: 85371e2e5: B2 code (before.jsonl, own-package kills, 4 tests, 7 mutants killed incl. m1). Next: B2 recompute on client-cost-emulated.md, M2 table, M1, B1 (A5)
2026-12-25 00:02 UTC: claimed. Next: the brief.

## Result

Done 2026-12-25: `claude/app-shell-phone-cell` f76be0311, PR 844 updated. Nothing run on a phone or the lab host.
B2: `costs.py` drops every pid alive in a new before-launch sample (`before.jsonl`, taken by `run.sh` after the force-stops); an `am_kill` counts by package only in the arm's own (its main process), the web view's processes by pid. 4 tests added, 7 mutants killed (m1's `inexact` mutant among them). Emulator's counted run recomputed (*derived*, each K visit's first sample standing in for `before.jsonl`): page kept ÷ Compose 1.90 × at peak (1.71–2.05), was 1.98 (1.78–2.12); after 1.49 ×; processor unchanged; Chrome ÷ page kept 1.10 ×. P1 still holds.
M2: A3's phone table is now the plan's: kill or above 2.5 × refutes; 2.05 × or under the emulator stands; between replaces it. One outcome per result; processor, after-visit PSS and Chrome reported with no bound.
M1: the plan's §A corrected to the laptop, with reasons (ledger 638cc5323): the relay must sit where `adb reverse` ends, and the server's host enters no pass or ratio.
B1: A5's commands built (`lab/viewer-shell/android/udp_dropped.sh`: the firewall rule added and removed, 5 first visits, void if the server logs a QUIC session). Read in the code: the shell cannot fall back. Its page is `client ws` to the loopback relay (no fallback for `ws`), the relay's leg to the server is QUIC, and its CSP admits only `ws://127.0.0.1:*`. Emulator (run 51691446433, behaviour only): the rule held, no QUIC session reached the server, 5 of 5 visits not exact with 0 frames, 70 relay sessions each "QUIC handshake: timed out". Action: APP-SHELL-WEBSOCKET-FALLBACK and its review appended (a shell form whose page has the product's fallback), before A5 is sat.
Dry run rerun at 78eec708a: 6 of 6 cost visits exact, no kill; the page kept's processes are its own. Gate: CI green on this branch merged onto release-v0 (1c9d52fc2, run 51695383631; 31298a997 at f76be0311, run 51708207319; on `claude/release-app-shell-phone-cell`). It was red once on two backticked paths to another branch, one of them older than this row; both fixed.
In plain words: the memory test was counting other apps' shared web-browser pieces as ours. With them taken out, our page in an app costs about 1.9 times the all-native app, not 2.0. The phone test now has one clear rule for "too much". The phone's tests run from the laptop, as the commands already did. The "network that blocks UDP" test is built, but our test app has no way to switch to its backup connection, so as built it fails by design. A new row will give it that backup before the phone evening runs it.
