state: done
started: 2026-12-22 02:08 UTC
heartbeat: 2026-12-22 06:12 UTC
by: BjVnCZyY
outputs: claude/htj2k-transports 1c5d953ea, PR 603 (draft, not merged)

## Plan

Decides nothing of its own: runs `docs/transport/evidence/exact-frames-under-loss.md` at `97962bda9` (on `claude/htj2k-transports`) as written.
1. Build what §8 owes, lab only, on `claude/htj2k-transports`: `claude/transport-arms`' driver onto the release; arms WT, WT', WS,
   H2 on stock nginx (one file + index, `Range`), H3 on the quinn `GET` path with `Range`; the jump to 40, the resume from the first
   byte not received, metric G; the TUN drop log; a relay and seed a visit; checks 1-5 each with its mutant watched failing.
2. Machines: two GitHub `ubuntu-24.04` runners (a workflow file of this branch's own, push-triggered, `contents: read`, no secret,
   actions pinned). A refused workflow push ends the row blocked, quoted. A form is one job on one runner.
3. Pilot per form (2 rounds) sets only the visit timeout, amended into the page before that form's counted rounds; then 10 counted
   rounds a form in each of two runs; rows committed as they land.
4. Verdict per form by `aa_rule.py --confirm --bar 0.05`; each cell against §7's prediction; saturation (busiest core) per form.
Checked by: the mutants firing; check 2's tallies; the page's commit cited in every row; a blind review row after.

## Resume

2026-12-22 06:12 UTC: results pushed at 1c5d953ea. gate --quick re-running after rebuilding the WASM client. Next: ledger done.
2026-12-22 06:11 UTC: results pushed at 1c5d953ea (§11, design.md, line doc). Running gate --quick. Next: ledger done.
2026-12-22 06:09 UTC: counted rows committed at 394ee5c41 (2000 visits, all jobs green); summary in rows/counted/summary.md. Next: results section in the evidence page, design.md line, line doc, done.
2026-12-22 06:00 UTC: counted runs in progress (run 50978390648 at c05f6be2d; do NOT push the branch until it ends).
2026-12-22 05:35 UTC: counted runs 1 and 2 in progress (run 50978390648 at c05f6be2d; do NOT push the branch until it ends). Next: artifacts, rows committed with plan off, summary, results.
2026-12-22 05:10 UTC: pilot done (rows/pilot-1, pilot-2); page amended with timeouts at 855df79fc/19613eb90 before any counted row. Counted runs 1 and 2, 20 jobs, at c05f6be2d (plan.json counted: do NOT push the branch until it ends, a push re-runs it). Next: download artifacts, commit rows with plan off, summary + aa_rule, results.
2026-12-22 04:54 UTC: pilot run 50973892182 (18561f4c3): 8 forms clean; b3-40 stopped on a WT handshake failure, b3-150 VOIDed an H3 visit whose fetches all failed. Fixed: such a visit counts against its arm at the limit. Pilot re-run at b3-150, b3-40. Next: commit pilot rows, timeouts amendment, counted.
2026-12-22 04:39 UTC: build done (driver, workflow, mutants fired on runners run 50968349728; F per §6 at 18561f4c3). Pilot running on runners, 10 forms, at 18561f4c3. Next: collect pilot rows + timeouts, commit, amend page with timeouts, counted mode.
2026-12-22 04:37 UTC: driver, workflow, smoke and mutants on runners pushed (up to bb84e7727); builder finishing. Next: pilot on runners, timeouts amended into the page, then two counted runs.
2026-12-22 04:12 UTC: driver in build (8a2f5fe36 wip pushed). Next: pilot on runners, timeouts amended into the page, then two counted runs.
2026-12-22 03:47 UTC: driver + mode-driven workflow in build (lab/htj2k-transports/). Next: pilot on runners, timeouts amended into the page, then two counted runs.
2026-12-22 03:22 UTC: GET path (8b550fc82) and TUN drop log (ad5b4bf69) pushed with mutants. Driver + mode-driven workflow being built (lab/htj2k-transports/, plan.json off|smoke|pilot|mutants|counted). Next: pilot on runners, timeouts amended into the page, then two counted runs.
2026-12-22 02:56 UTC: container restarted 02:5x; GET path and TUN drop log committed (8b550fc82, ad5b4bf69, unpushed), finishing gate and push. Next: the driver.
2026-12-22 02:38 UTC: build in flight: server lab-get H3 with Range + TUN drop log (fixture, nginx, runner setup pushed). Next: the driver.
2026-12-22 02:30 UTC: fixture (dbts_b1 HTJ2K, series.bin envelopes + index, §9 sizes matched as codestream bytes), nginx 1.29.8 from the web image's digest, runner setup green (runs 50952981093, 50954050624) at 3e1e24442/a32b4fb55. In flight: server lab-get H3 with Range + TUN drop log. Next: the driver.
2026-12-22 02:12 UTC: probe on ubuntu-24.04 runners (1758071e0, then the modprobe fix): user netns, /dev/net/tun, bbr (after modprobe tcp_bbr) and tcp_notsent_lowat 16384 writable in the netns; nginx 1.24 stock there, product ships 1.29. Next: the build owed by §8 (server lab-get H3 with Range + TUN drop log; fixture + nginx; driver), then the pilot workflow.
2026-12-22 02:08 UTC: claimed. Next: the brief.

## Result

1. **Run, outcome C on every lossy form** (measured, 2026-12-22): `claude/htj2k-transports` `1c5d953ea`, `docs/transport/evidence/exact-frames-under-loss.md` §11; rows `lab/htj2k-transports/rows/counted/` (2 000 visits, runner run 50978390648), page amended from the pilot before any counted row at `19613eb90`.
2. Build owed by §8, on the branch: the H3 `GET` path (`--features lab-get`, Range), the TUN drop log, nginx 1.29.8 from the web image's digest, the `dbts_b1` fixture, the driver and a plan-driven workflow; each check's mutant fired on a runner (run 50968349728).
3. Fill: WT ties H3 and beats HTTP/2 and WS (H2 ×1.01–1.06 at 40 ms, ×1.05–1.23 at 150 ms). Jump: every HTTP arm reaches frame 40 in ×0.30–0.55 of WT's time, clean forms included (WT 1.8–3.9 s, HTTP 0.95–1.35 s). Worst wait: H3 longest at 150 ms; nothing decided at 40 ms.
4. Against §7: the page's lean refuted (TCP F out of band at `r1-150`, `r3-150`; H3 J and G out of band); WT's J was predicted ~1.0–1.1 s.
5. Interventions: bbr read back every TCP visit; loss 0.98–1.04 / 2.94–3.04 % each way, runs ~4 on `b`; 0 VOID; 3 visits failed by the link (2 WT handshakes, 1 H3 fetch), counted at the limit. Host never saturated (busiest core ≤0.28 a visit).
6. Fixtures: two GitHub `ubuntu-24.04` runners a form, Chrome 158, the relay's model at 20 Mbit/s; nothing for a phone, a radio, CUBIC/BBRv3 or Firefox/Safari.
7. Gate `--quick`: fails only at `check_links.py` on 3 links already broken on `claude/release-v0` (`docs/cloud-queue.md` 9, 230; `docs/av1/queue.md` 180), files this branch does not touch; log `docs/queue/HTJ2K-TRANSPORTS-RUN/gate.log`. Steps after it did not run here.
8. PR 603 (draft) carries it; not merged. HTJ2K-TRANSPORTS-RUN-REVIEW is next.

**For the owner, in plain words:** no contender won outright, so nothing changes yet. Our server loads the series a little faster than an ordinary HTTP/2 server, but a jump to a far image mid-load shows two to three times sooner on every ordinary web server, even without loss, because our server finishes frames it has already started before answering. That queueing is the thing to look at next.
