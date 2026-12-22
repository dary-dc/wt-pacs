state: done
started: 2026-12-22 14:28 UTC
heartbeat: 2026-12-22 16:28 UTC
by: XfcQ81dr
outputs: claude/sent-bytes 79fb22b18, draft PR 633

## Resume

2026-12-22 16:25 UTC: results pushed 5596b4e10 (§9, design.md, summaries). Next: gate --quick, draft PR into claude/release-v0, line doc with PR number, ledger done
2026-12-22 16:22 UTC: counted rows committed 16bc8410d (720 visits, none VOID/TIMEOUT). Next: summary.py + analyse.py into lab/sent-bytes/rows/counted/, §9, design.md, line doc, PR
2026-12-22 16:04 UTC: counted run 51092858650 in progress at 16:04 (started 15:16). Next: artifacts -> lab/sent-bytes/rows/counted/, summaries, §9
2026-12-22 15:44 UTC: counted run 51092858650 in progress (6 jobs, ~half done at 15:45). Next: artifacts -> lab/sent-bytes/rows/counted/, summaries, §9
2026-12-22 15:25 UTC: counted run 51092858650 in progress (6 jobs started 15:16). Next: artifacts -> lab/sent-bytes/rows/counted/, summaries, §9
2026-12-22 15:15 UTC: counted run 51092858650 at 4ca20cf5b (page 81fd58b36 = protocol with timeouts), 6 jobs, ~70-90 min; branch plan now off (613655ef1), later pushes queue an idle run. Next: download artifacts into lab/sent-bytes/rows/counted/, summary.py + analyse.py, §9 results, design.md, glossary done, line doc, PR
2026-12-22 15:07 UTC: pilot run 51088944865 at c716aaabc in progress. Next: timeouts.json from its artifacts, amend page §7, counted
2026-12-22 14:57 UTC: smoke green (rows/smoke, run 51086017736): count check exact, every form ran incl. the kernel link. Pilot running at c716aaabc (plan pilot). Next: timeouts.json from pilot artifacts, amend page §7, then counted (plan counted, then a plan-off push)
2026-12-22 14:44 UTC: smoke run 51086017736 at d8306c82c (3 forms x 6 arms x 1 round). Next: read its logs/rows; fix; pilot (sets timeouts, amended into page); counted 2 runs x 3 forms
2026-12-22 14:43 UTC: rig code pushed (eb02c3046): tests 23 pass, 10 mutants killed. Next: plan.py args, workflow sent-bytes.yml, runner-setup modprobe netem/tbf/bridge, smoke on runners
2026-12-22 14:35 UTC: page pushed at cb774ec28 (protocol, not run). Building the rig: relay byte tally, server counters+cc trace per visit, forms c150-q400 and c150-kernel, arms WT-window/WT-bound/WT-burst, workflow sent-bytes.yml
2026-12-22 14:34 UTC: 14:55 branch claude/sent-bytes pushed (release-v0 + htj2k-transports 3f1c108eb + telemetry-into-product 401704b4d merged). Next: page docs/transport/evidence/sent-bytes.md (decision, definition, theory, protocol) pushed before any counted run; then rig: relay bytes, quinn counters, cc trace summary, queue form, arms WT-window/WT-bound/WT-burst, a kernel-qdisc link; workflow sent-bytes.yml
2026-12-22 14:28 UTC: claimed 14:29; next: claude/sent-bytes from release-v0 + merge htj2k-transports 3f1c108eb (rig) and telemetry-into-product 401704b4d (both reviewed ready); then theory+definition page
2026-12-22 14:28 UTC: claimed. Next: the brief.

## Result

Done 2026-12-22: `claude/sent-bytes` 79fb22b18, draft PR 633 into `claude/release-v0` (carries `claude/htj2k-transports` 3f1c108eb and `claude/telemetry-into-product` 401704b4d, both reviewed ready; one Cargo.toml conflict resolved).
Page `docs/transport/evidence/sent-bytes.md`: pre-registered at cb774ec28, pilot timeouts amended at 81fd58b36, counted run 51092858650 cites it; 720 visits on runners, none VOID or TIMEOUT, every frame exact; rows `lab/sent-bytes/rows/counted/` with summary.md and medians.md.
(a) Metric defined (glossary): sent-bytes ratio = bytes on the wire to one reader / frame bytes it needed, split headers / resent / unshown, floor 1.04 (met: 1.038). Server's count = link's count to 0.0 % on every visit. CPU per visit beside it.
(b) Outcome S (measured): the 150 ms overflow is quinn's bbr, not the relay: ratio 2.11 through the relay, 2.05 through a kernel qdisc (netem+tbf in a router namespace), kernel bbr 1.07. Offered/crossed tracks window/path (2.03 vs 2.03). Not Startup (1.8 % of lost bytes).
Fix rule: bbr-bound halves bytes (x0.53) and server CPU (705 -> 290 ms), F/G/J better through the relay; through the kernel link F worse by 1.5-1.8 % (G, J better), so nothing proposed by the rule; no default changed. Send window cap: F x2.1 worse. GSO off: no byte change.
Refuted: P4 (400 ms queue still 1.63), P5 (send window), P10 (CPU falls faster than packets). Also measured: a jump makes WT's server write ~29 % extra frame bytes (re-asked frames written twice); WS does not.
Fixtures: GitHub ubuntu-24.04 runners, headless Chrome, dbts_b1 HTJ2K, 20 Mbit/s, 150 ms, tail-drop 100/400 ms, no random loss; busiest core <= 0.16. Not a phone, not 40 ms.
Checks: rig tests 23 pass, 10 mutants killed; cargo test (telemetry, lab-get, lab-levers) 199 pass; check_links same 3 pre-existing; gate.sh cannot run here (WASM package missing; log in docs/queue/SENT-BYTES/).
Owner: whether bbr-bound's half the bytes and CPU and faster jump are worth a 1.5-1.8 % slower full fill on one link model (the rule as written says no); the duplicate frames on a jump are a separate wire question.
