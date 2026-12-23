state: done
started: 2026-12-23 17:32 UTC
heartbeat: 2026-12-23 20:40 UTC
by: fiEUu1wf
outputs: claude/native-load-run 54e5a2383, draft PR 777

## Resume

2026-12-23 20:21 UTC: results, design lines, line doc pushed (137329b3d); fix rows WS-DEAD-READER-FIX(+REVIEW) appended on the ledger. Waiting for hold run 2 (51417121178); then its rows into §7, PR, done.
2026-12-23 20:19 UTC: §7 Results pushed (2d9a476a2); hold run 2 rerun (51417121178) still running. Next: design.md lines (native, transport), line doc, fix rows WS-DEAD-READER-FIX(+REVIEW) on the ledger, PR into claude/native-load-baseline, ledger done.
2026-12-23 19:58 UTC: counted: main (8 jobs) and hold run 1 still running, hold run 2 rerun running; second and trace rows in. Next: rows, summary, §Results.
2026-12-23 19:38 UTC: counted: trace and second-order jobs done; main and hold running. Next: rows, summary, §Results.
2026-12-23 19:19 UTC: counted run 51411941859 in progress; hold run 2 stopped on a /proc race, fixed at 58e405e8d and rerun as run 51417121178 (only that job). Next: collect rows of both runs into lab/load-by-transport/rows/counted/ (drop the stopped hold run 2 partial to rows/stopped/), summary.py, §Results.
2026-12-23 19:08 UTC: counted run 51411941859 (18 jobs) in progress since ~19:00; local server tests (default, lab-levers, telemetry) pass; the full gate needs the WASM pkg (wasm-pack absent here) — named, not run. Next: rows to lab/load-by-transport/rows/counted/, summary.py, §Results, design.md lines, line doc, PR.
2026-12-23 18:53 UTC: A3 at cf5c911b1 (pilot: N=64 not carried; count N=1,16). Counted run started at 062401aa7 (18 jobs, ~1.5-2 h). Next: wait (gh api actions/runs?branch=claude/native-load-run), download rows to lab/load-by-transport/rows/counted/, summary.py, §Results.
2026-12-23 18:32 UTC: pilot run 51401874358 still running (started 18:07). Next: read pilot rows, commit rows/pilot/, A3 amendment, mode counted.
2026-12-23 18:13 UTC: pilot run 51401874358 in progress (4 jobs, ~45 min). Next: read pilot rows, commit rows/pilot/, A3 amendment, mode counted.
2026-12-23 18:04 UTC: adcfefbfa: pilot running (plan.json mode pilot, 4 jobs). Next: read pilot rows (gh api actions/runs?branch=claude/native-load-run), commit to rows/pilot/, amend A3 (timeouts, N carried, clients' saturation), set mode counted.
2026-12-23 18:02 UTC: smoke 2 run 51399308074 in progress; gate step for readings/summary tests added locally (uncommitted). Next: read smoke 2, then plan pilot.
2026-12-23 17:51 UTC: e300fcd22: smoke 2 (first smoke found browser kill and switch-count bugs, fixed). Next: read smoke 2 (gh api actions/runs?branch=claude/native-load-run), then plan.json mode pilot.
2026-12-23 17:47 UTC: A2 pushed at 61589fc45; smoke run 51397810342 in progress (3 jobs). Next: read smoke rows/logs, fix driver, then plan.json mode pilot, amend timeouts/saturated N, then counted.
2026-12-23 17:44 UTC: 3640f1635 pushed: driver lab/load-by-transport + workflow (smoke mode) + --ack-every lever. Next: read the smoke run (gh api actions/runs?branch=claude/native-load-run), fix, then A2 amendment (WS' A/A, police form, flood pilot, no lab-get feature) into the page, pilot, counted.
2026-12-23 17:33 UTC: branch claude/native-load-run c4dba1c2f: native-load-baseline + PR 724's server commit (deploy conflicts left to PR 724) + native-fill-close. Next: read lab tooling (htj2k-transports/run.mjs, sent-bytes §5 namespaces, ceiling.py, order.mjs), build lab/load-by-transport driver + workflow.
2026-12-23 17:32 UTC: claimed. Next: the brief.

## Result

Done. `claude/native-load-run` at `54e5a2383`, draft PR 777 into `claude/native-load-baseline`. `docs/server/evidence/load-by-transport.md` §A2 and §A3 were pushed before the count (`cf5c911b1`), then §7 with the results.
* Built: `lab/load-by-transport/` (driver, the kernel link's four forms, flood, page, summary; tests mutated) and a new workflow on this branch. Server: `--ack-every`, a lab lever, tested and mutated. Cherry-picked: PR 724's server commit and PR 765's close fix.
* Departures, each amended before the count: WS′ added as the A/A copy that `aa_rule` needs; `police` defined (m3); the pilot floods with `flood.py` because `ceiling.py` stops at 200 Mbit/s; `lab-get` no longer exists. The pilot found that no link carries N = 64 on the runners, so the count is N = 1 and 16.
* Measured: 984 counted visits, every frame exact. Runs 51411941859 and 51417121178, rows in `lab/load-by-transport/rows/counted/`.
* Verdict (§5's rule; scope: runners, kernel link, N ≤ 16): the native client does not match the WebSocket on BBR. It loses on the server's CPU a MB (6–13 ×), memory a session (15.7–16.5 MB against 8.4–9.5) and bytes (1.2–2.8 a byte needed against 1.04–1.10). It matches on kernel memory. These costs are the server's, since NQ is within 4 % of WT on memory. `bbr-bound` brings bytes to 1.06–1.14. WT on `bbr` saturates the server's core first, at 16.
* P3 and P4 refuted: CPU 19–24 ×, and quinn and Chrome acknowledge alike on `bbr`. P1 and P2 hold, judged at 16. P5 and P6 hold. A vanished reader's WebSocket place was still held at 120 s in every round, so WS-DEAD-READER-FIX and its review were appended.
* Limits: on the runners the router's softirq runs on the server's core. The full gate did not run here (no `wasm-pack`): the server tests, the lab tests, the link check and the comment budget pass.
* Plain words: an app reader costs the server what a browser on WebTransport does, about 6 to 13 times the WebSocket's processor time per MB and twice its memory. The server's sender causes this, and its bounded mode cuts most of the waste.
* Owner: whether `bbr-bound` becomes the default (already open in `docs/transport/design.md`). This run adds that it cuts both the bytes and the server's CPU.
