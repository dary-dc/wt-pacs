state: done
started: 2026-12-22 13:11 UTC
heartbeat: 2026-12-22 16:16 UTC
by: kzdXMMru
outputs: claude/jump-wait 0e5fd1813, draft PR 632

## Resume

2026-12-22 16:14 UTC: rows committed (c40, c150, 2 runs); both candidates pass; by the page's rule the simplest (WT1, stop in flight) is proposed: d6959ad1c reverted at the tip. Next: page §6, design T3, ADR note, line doc, draft PR
2026-12-22 16:08 UTC: c40 counted rows committed (WT and WT1 J x0.59-0.64, about 0.7 s sooner; F tie; S not conclusive); c150 jobs still running. Next: c150 rows, summary, page §6
2026-12-22 15:51 UTC: counted run 51080786196 still running (~95 min); waiting
2026-12-22 15:25 UTC: counted run 51080786196 ~75 min in; waiting (background poll). Next as before
2026-12-22 14:56 UTC: counted run 51080786196 ~35 of ~90 min. Local gate stops at check_links on 3 links unresolved on the base too (docs/av1/queue.md:180, docs/cloud-queue.md:9,230); contract 259/259 (wasm built), type-check, downloader and checks tests pass by hand
2026-12-22 14:31 UTC: counted run 51080786196 in flight (started ~15:00 UTC by the runner clock); waiting in 30-min blocks. Next: artifacts into lab/htj2k-transports/rows/jump-wait/, jump_wait_summary.py, page §6, transport design T3 line, the ADR note, line doc, draft PR into claude/htj2k-transports
2026-12-22 14:21 UTC: e1b08c51a: counted run 51080786196 (c40, c150 x runs 1, 2; 6 arms x 4 kinds x 10 rounds; ~90 min) in flight; smoke 51077501673 green. Next: download its artifacts into lab/htj2k-transports/rows/jump-wait/, python3 lab/htj2k-transports/jump_wait_summary.py OUT rows..., results into the page §6, design.md's line, the line doc, PR
2026-12-22 14:06 UTC: e939c902b: page amended before counted (pilot net logs; candidates WT1 4bb4789f9, WT d6959ad1c). Smoke run in flight; then jump-wait.json mode counted (2 forms x 2 runs), then jump_wait_summary.py on the rows, results in the page §6
2026-12-22 13:48 UTC: pilot run 51069583218 still in flight (started ~13:56); local commits a summary script and the workflow's path filter pushed. Next: read the pilot, set mode counted
2026-12-22 13:29 UTC: pilot run 51069583218 (c40, c150, 5 arms x 5 kinds x 2 rounds, net logs) in flight; jump_wait_summary.py committed locally (push waits: a push re-runs the workflow). Next: read the pilot, set mode counted with its timeouts
2026-12-22 13:26 UTC: e558cdbeb: page pushed (decision, sources, predictions) before any counted run. Pilot run 51068530014 (c40, c150, net logs) in flight; 51069050698 cancelled (a page push re-ran the pilot). Next: read the pilot, set jump-wait.json to counted with WT0' and its timeouts
2026-12-22 13:23 UTC: 621365e0d: rig (WT0 arm, kinds move/back/scroll, net logs); pilot run 51068530014 on c40,c150 in flight. Next: the page with the decision and predictions pushed before counted; read the pilot's net logs (gh api runs/51068530014/artifacts)
2026-12-22 13:21 UTC: 4bb4789f9: the client change (stopFrames on a want leaving its run) behind a contract clause and a downloader test, mutated. Measured from §11's rows: WT's frames 5 (40 ms) and 5-7 (150 ms) land before 40. Next: the rig's kinds move/back/scroll, arm WT0 (base client), a net-log pilot, then the page and the counted run
2026-12-22 13:13 UTC: claude/jump-wait from claude/htj2k-transports c05f..tip (the rig, PR 603); reading the rig and the client; next: step 1 from the counted rows and a net-log run
2026-12-22 13:11 UTC: claimed. Next: the brief.

## Result

Outcome P: the client's stop of the fill frames in flight that a new want dropped is proposed (draft PR 632 into claude/htj2k-transports, tip 0e5fd1813; client = 4bb4789f9).
Where the wait went (measured, net logs of the pilot): several fill frames are on the wire at once; the asked frame waited behind them and for room in quinn's 10 MB send window (sourced).
Counted run 51080786196 (page e939c902b, rows lab/htj2k-transports/rows/jump-wait/): J today 1.81-1.85 s (40 ms), 3.07-3.33 s (150 ms); with the stop 1.09-1.15 s and 2.30-2.41 s, 0.70-0.92 s sooner, aa_rule better on both forms; fill tie; scroll not conclusive, never worse; the return to frames 5-15 x0.86-1.00, fewer packets.
H2 and H3 still 0.95-1.24 s. A second candidate (late arrivals stopped at their head, d6959ad1c) reaches 1.49-1.50 s at 150 ms; reverted at the tip by the page's simplest-first rule.
Fixtures and limits: dbts_b1 frames 0-15 and 40; relay model, clean, 20 Mbit/s, 40 and 150 ms; BBRv1; 4-vCPU runners, headless Chrome 158; TypeScript client only (WASM does not stop, named); not a blind run; a move wants frame 40 alone.
Docs: docs/transport/evidence/a-jump-during-a-fill.md; transport design T3; docs/adr/reject-server-cancel.md corrected in place; WIRE.md, CLIENTS.md; line transport.md.
Gate: local stops at check_links on 3 links unresolved on the base too; contract 259/259, type-check, tests run by hand (docs/queue/JUMP-WAIT/gate.log).
Owed: a blind review of the run and the change.
Owner: whether to take d6959ad1c too (150 ms jump 1.5 s instead of 2.3-2.4 s).
