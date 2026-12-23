state: done
started: 2026-12-23 04:45 UTC
heartbeat: 2026-12-23 08:00 UTC
by: fMrAZnKr
outputs: claude/tcp-controllers 21063ded1, PR 723

## Plan

Decides: whether the fill's end, a frame's wait and an ask follow the controller or the transport (QUIC vs TCP), under loss.
Simplest first: the transports rig (`lab/htj2k-transports/run.mjs`, the release's downloader and the series-server) as it is,
two arms added and a few forms; no new driver. Arms, in a Williams order a round: WT-cubic (`cubic-restart`), WT (`bbr`),
WT-delivered (`bbr-delivered`), WT' (A/A of WT), WS-cubic and WS (the kernel's `cubic`, `bbr`: the server namespace's default,
read back per socket by `ss -i`). Cells: c40, r1-40, b1-40 (20 Mbit/s, 40 ms), r1-60-50 (50 Mbit/s, 60 ms), c40-q400 (deep
queue), c40-police (a 10 ms bucket: the same drops as a policer, derived). Readings F, G (longest wait), J during a fill, sent
and resent bytes, the relay's drops, the server's CPU; a core over 95 % voids the visit. Page with predictions pushed before
smoke; smoke, pilot (timeouts), counted two runs × ten rounds on GitHub runners (new workflow on this branch only).
Checked by: aa_rule against WT'; crossed pairs only speak of the transport; the mutant `cubic` must fire check 1 on WS.

## Resume

2026-12-23 08:00 UTC: results in at 9ad6d4772 (§10, §11, design.md T6, line doc). Next: fix row + review appended to the queue file, draft PR into claude/fast-link-run, scratch merge line-doc check, done
2026-12-23 07:46 UTC: r1-40 counted rows committed; summary.py gains J p90 and re-dials (tested). r1-60-50 still running (due ~08:15). Next: its rows, summary.md, §10, design.md line, fix rows
2026-12-23 07:25 UTC: waiting on r1-40 and r1-60-50 counted jobs (run 51258674562). Found so far: WS-cubic re-dials on b1-40 (17 of 40 visits' last socket carried <0.95 of the bytes owed: derived); product deploy sets no TCP controller. Next: rows, summary.md, §10, fix row
2026-12-23 07:14 UTC: b1-40 counted rows committed; r1-40 and r1-60-50 running. Next: their artifacts, summary.md, §10
2026-12-23 06:54 UTC: waiting on counted run 51258674562's lossy forms (r1-40, b1-40, r1-60-50). Next: their artifacts, summary.md, §10
2026-12-23 06:44 UTC: clean forms' counted rows committed (c40, c40-q400, c40-police: 720 visits, none VOID); lossy forms r1-40, b1-40, r1-60-50 still running. Next: their artifacts, summary.md, §10
2026-12-23 06:23 UTC: counted run 51258674562 running since ~05:58 (c40 jobs due ~07:10, the CUBIC-heavy forms ~08:30). Next: artifacts into lab/tcp-controllers/rows/counted, summary.md, §10
2026-12-23 06:03 UTC: counted run 51258674562 still running. Local gate --quick stops at its prerequisites (the WASM client unbuilt; wasm tools not in this container): ran by hand the steps this change touches: comment budget ok, line docs ok, checks.test 28/28; check_links 3 unresolved and personal-path hits in runner rows, both as on claude/fast-link-run. Next: counted artifacts
2026-12-23 05:44 UTC: counted run 51258674562 running (12 jobs); line doc trimmed to 11 983 B (pushed). Next: on completion, artifacts into lab/tcp-controllers/rows/counted, summary.md, page §10, design.md line, line doc entry, gate, draft PR into claude/fast-link-run
2026-12-23 05:42 UTC: pilot rows and timeouts in at 13306dc75 (page amended before counted); counted run started at 1b10625d1, 12 jobs, ~2.5 h for the CUBIC-heavy forms. Next: artifacts into rows/counted, summary.py, §10 results, design.md line, line doc trimmed under 12 288, draft PR into claude/fast-link-run
2026-12-23 05:32 UTC: pilot run 51253934236: four forms done, r1-40 and r1-60-50 running (CUBIC visits 90-170 s). Next: artifacts into rows/pilot, timeouts.json, page §7 amended, plan counted
2026-12-23 05:12 UTC: smoke rows committed (0a1d13e03, 72 visits none VOID, sockets read cubic/bbr); pilot run 51253934236 running. Next: its timeouts into lab/tcp-controllers/timeouts.json and page §7, then plan.json counted
2026-12-23 04:52 UTC: page ad45c52f5 pushed (pre-registered); summary.py pushed; smoke run 51250416845 running 6 jobs. Next: read smoke rows, then plan.json mode pilot, timeouts, page amend, counted
2026-12-23 04:49 UTC: 13c22bab5: rig arms WT-cubic, WS-cubic, three forms, workflow tcp-controllers.yml at smoke (pushed). Next: the page with predictions, then pilot, timeouts, counted
2026-12-23 04:47 UTC: branch claude/tcp-controllers made (fast-link-run + sent-bytes-fix merged, 41c4e412f); next: the page, then the rig's arms and forms
2026-12-23 04:45 UTC: claimed. Next: the brief.

## Result

Done: `claude/tcp-controllers` at `21063ded1`, draft PR 723 into `claude/fast-link-run` (sent-bytes-fix merged in, line doc trimmed to 12 285 B). Page `docs/transport/evidence/tcp-controllers.md` pre-registered at `ad45c52f5`, timeouts amended at `13306dc75`.
Run 51258674562 on runners (4 cores, Chrome 158, kernel 7.0.0, `dbts_b1` 2 MB frames, the relay at 20/50 Mbit/s, 40/60 ms): 1 440 visits, six forms × six arms (WT bbr/cubic-restart/bbr-delivered, WT′, WS bbr/cubic), none VOID or TIMEOUT, every frame exact; busiest core ≤ 0.57.
Measured: the fill follows the controller (CUBIC ×6.1–6.3 of BBR at 1 % random loss, ×20.5–20.8 at 50 Mbit/s, ×2.6–3.4 bursty); WS ×0.93–1.07 of WT under the same family, clean too. Head-of-line blocking not shown by the rule; under CUBIC WS's ask ×1.27–1.30 later at r1-40 (theory: the frame in hand finishes first on a byte stream).
Found, with actions: the deploy sets no TCP controller (fallback on the host default): TCP-CONTROLLERS-FIX and its review appended; WS-cubic re-dials on bursty loss, 17 of 40 visits (derived), in that fix; WT's fill after a jump ×1.16–1.27 WS's, already FILL-WRITTEN-ONCE.
Gate: --quick stops at its prerequisites here (WASM client unbuilt, its tools absent); steps touched run by hand, green but two pre-existing (links, runner paths), as on claude/fast-link-run.
For the owner: yes, a WebSocket can run BBR; for filling a series QUIC is the same within 1–7 %, and loss changes the controller's cost (×2.6–21), not the transport's. Choose the controller; put the WebSocket on bbr.
