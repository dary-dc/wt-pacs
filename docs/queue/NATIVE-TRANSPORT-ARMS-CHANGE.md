state: done
started: 2026-12-25 20:59 UTC
heartbeat: 2026-12-25 23:29 UTC
by: era9wYme
outputs: claude/native-transport-arms-change e18b94876, draft PR 925

## Resume

2026-12-25 23:28 UTC: 2f0dae557: counted rows committed (run 51855914214, 0 void). Next: §12.6 results, design line, lines doc, plan off, gate, done.
2026-12-25 23:04 UTC: Counted job run 51855914214 at 1d974a23a in its visits (23:04). Next: its artifact into rows/counted/, §12.6, design line, lines doc, done.
2026-12-25 22:34 UTC: Counted job run 51855914214 at 1d974a23a still in its visits. Next: download its artifact into lab/native-transport-change/rows/counted/, §12.6 results, design line, lines doc, done.
2026-12-25 22:14 UTC: 1d974a23a: pilots done (rows/pilot-1, pilot-3), §12 amended before counted rows; counted job (mutant then 10 rounds) run 51855914214 in flight. Next: download its artifact into lab/native-transport-change/rows/counted/, write §12.6 results, design line, lines doc, done.
2026-12-25 22:00 UTC: Pilot 2 (51852236329) stopped at the switch-client's '-' columns; fixed 0c950db8c, pilot 3 in flight. Next: read it; then plan.json mutant, then counted.
2026-12-25 21:42 UTC: Pilot 1 (run 51849905653) rows committed: app arms all work, HE3 moved; NQ arms void (cert hash not read; fixed e6aeda7f0). Pilot 2 run 51852236329 in flight. Next: read it; if NQ arms work, plan.json mode mutant, push, then counted.
2026-12-25 21:11 UTC: 5394e0527: app, driver, readers, workflow pushed; draft PR 925 into claude/release-v0. Pilot run 51848582855 in flight (plan.json mode pilot). Next: read its artifact (gh api actions/runs/51848582855), fix, then mutant then counted (edit lab/native-transport-change/plan.json, push).
2026-12-25 21:04 UTC: 7a511234d: §12 protocol pushed on claude/native-transport-arms-change (release-v0 + native-transport-arms merged). Next: lab/native-transport-change (app, driver, wire reader), workflow, pilot.
2026-12-25 20:59 UTC: claimed. Next: the brief.

## Result

Done: `docs/transport/evidence/native-transport-arms.md` §12 (protocol 7a511234d, amended before counted rows at 1d974a23a) and §12.6 (results) on `claude/native-transport-arms-change` e18b94876, draft PR 925 into `claude/release-v0` (holds PR 900, merged in).
Measured, Android 16 emulator on a GitHub runner, HttpEngine 133.0.6876.3, OkHttp 5.5.1, dbts_b1 frames 0-15, loopback shaped to 20 Mbit/s, Wi-Fi lost with cellular up: run 51855914214, 10 counted rounds, 140 visits, 0 void, every frame exact; rows in `lab/native-transport-change/rows/counted/`.
By the pre-registered rule: L-HE3. HttpEngine HTTP/3 (migration on, app re-asks after an error) ended 10/10 whole, median added wait 0.38 s against our raw QUIC migrate's -0.04 s (bar 0.5 s, inside by 0.08 s). HE2 0.66, OK2 0.72, OKWS 0.89 s: outside the bar.
Check 3 failed: HttpEngine moved its connection in 5 of 10 switches (4 x ERR_NETWORK_CHANGED, 1 protocol error; the app's re-ask carried those); HE3-off has the same median 0.38 s plus one 14.6 s wait. The mutant fired (0/3 moved against 3/3), so the switch tells on from off.
Ours (NQM) moved 10/10; the reader's longest wait in a switch visit 1.0 s against 1.7-2.1 s for every platform client.
Our reconnect (NQR) lost to its implementation: lab/switch-client's make-before-break keeps frame 8 on the dead Wi-Fi connection until quinn's 30 s idle timeout, 10/10 (A 23.9 s); does not move the outcome.
Not measured: a phone's times, the host's CPU, iPhone, no-cellular-up changes, Wi-Fi's return.
Gate: scripts/gate.sh --quick --no-browser stops at the WASM prerequisite in this container; CI's gate on PR 925 fails at the server image build on `lab/native-arms` missing from the build context, as it does on PR 900 (not this change). Python readers' tests pass, each mutated.
Owner: whether HttpEngine's 0.08 s margin and half-rate migration are enough to lean on it at a change, or a phone run first; and whether the switch-client reconnect's keep on Wi-Fi lost is fixed.
