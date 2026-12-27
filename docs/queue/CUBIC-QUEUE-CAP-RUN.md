state: done
started: 2026-12-27 02:24 UTC
heartbeat: 2026-12-27 04:55 UTC
by: 2P8UgBvP
outputs: claude/cubic-queue-cap f9521e4d3, PR 1045

## Resume

2026-12-27 04:53 UTC: Results pushed 6fb884f8b (§The run in the protocol's page; page, design.md, line doc corrected). Next: gate --quick --brief log, append review and design rows to the queue file, PR 1045 body, done.
2026-12-27 04:51 UTC: Both runs done, rows+summaries pushed e86d132c0. Next: results section in docs/transport/evidence/cubic-queue-cap.md, the page cubic-on-a-deep-queue.md and design.md line corrected, line doc, review + design rows appended, PR 1045 body, done.
2026-12-27 04:41 UTC: Viewer cells 259/320 pushed 166b45a9c. Resume: FIRST=<next round> appending.
2026-12-27 04:21 UTC: Viewer cells 123/320 pushed a9ddf1178. Resume: FIRST=<next round> appending.
2026-12-27 04:03 UTC: Viewer cells running, rows pushed ca275140b; lab/cubic-queue-cap/viewer_summary.py reads them. Resume: FIRST=<next round> appending (same env as before).
2026-12-27 04:02 UTC: Viewer cells running (run.mjs ARMS=C,B,Q2,Q3 LINKS=R1D,R2D,WIFI,R1I,R2I,K01,K1,P50,P30,K0 RUNS=8 SEED=20261227) into lab/cubic-queue-cap/rows-viewer-2026-12-27.jsonl; fixture built here (demo-series dbts_b1 by scripts/demo-series.sh, wasm-pack 0.15.0). If stalled: FIRST=<next round> appending. Then summary, the page's results section, design.md line, review row.
2026-12-27 03:43 UTC: Long cells done, 144 rows + summary pushed 57f317586: P2 refuted both arms on NB500. Next: viewer fixture (rustup target wasm32, cargo install wasm-pack 0.15.0, client/transport builds, gen_dev_cert, PYTHON=python3 scripts/demo-series.sh demo-series dbts_b1), then run.mjs.
2026-12-27 03:19 UTC: Long cells 99/144 pushed 78016676e. Resume as before.
2026-12-27 02:59 UTC: Long cells 60/144 pushed 799f32b2d (lab/cubic-queue-cap/long_summary.py reads them). Early: NB500 Q share 14-20 points under C in 3/3 rounds (P2 refuted so far). Resume: --first <next round> appending; then viewer fixture and run.mjs.
2026-12-27 02:48 UTC: Long cells running, 39/144 rows pushed b430798cb. Resume as before: --first <next round> appending; then the viewer fixture and run.mjs.
2026-12-27 02:34 UTC: Long cells running (long_cells.py, 144 visits, ~80 s each) into lab/cubic-queue-cap/rows-long-2026-12-27.jsonl, round 0 pushed 1fe1cebdc. If stalled: rerun with --first <next round> appending to the same file. Next: viewer fixture (wasm32 target, wasm-pack 0.15.0, client/transport builds, gen_dev_cert, scripts/demo-series.sh dbts_b1 with PYTHON=python3), then run.mjs ARMS=C,B,Q2,Q3 SEED=20261227 RUNS=8 LINKS=R1D,R2D,WIFI,R1I,R2I,K01,K1,P50,P30,K0.
2026-12-27 02:25 UTC: Started on claude/cubic-queue-cap at 67f74ccb3. Next: build release with lab-levers, long cells (lab/scripts/long_cells.py --plan, then run), then the viewer fixture (traces fetched; demo series dbts_b1-q8-g8 via scripts/demo-series.sh) and run.mjs ARMS=C,B,Q2,Q3 SEED=20261227 RUNS=8.
2026-12-27 02:24 UTC: claimed. Next: the brief.

## Result

Ran the protocol as written on the relay: 144 long-cell visits and 320 viewer-cell visits (`claude/cubic-queue-cap` f9521e4d3, raw rows in lab/cubic-queue-cap/, results in docs/transport/evidence/cubic-queue-cap.md §The run). One visit was kept out (VOID).
The candidate is retired. P2 is refuted for both arms: on NB500 the capped flow's share was 11–21 points under cubic-restart's in every round, held at 4 packets until a let-go at ~4 s.
P1 is refuted: it let go in every R1D visit when the trace's rate fell. The jumps were in bound: Q2 took 1 328 ms on R1D and 682 on R2D, against B's 1 721 and 772.
P3 holds. P4 fails for Q2 (0.944 against 0.95). P5 fails on K01's fill (x1.18 and x1.27).
Where the cap held: the queue was 26 ms against 107, the rate within 1 %, and Wi-Fi's jump 0.57 x C's.
Host: C held 30.00 Mbit/s on CELL-LONG, so these cells are not host-bound. Scope: rates of 30 Mbit/s and under, two traces, no phone.
Corrected in place: the page's §5, design.md's line and the line doc. PR 1045's body was updated.
The protocol's range rule could not pass a Q that was faster in every round. This is named in the results for the review.
Gate --quick stops at check_links.py on 3 links it also fails at 67f74ccb3, the build's head. The steps past it were not run; CI is to be read.
Appended: CUBIC-QUEUE-CAP-RUN-REVIEW, CUBIC-QUEUE-CAP-REWORK and its review.
Owner: cubic-restart stays with the jump's measured cost on deep mobile queues (1.6–1.7 x BBR's here), unless the rework row finds one change that fixes both refuted cells.
