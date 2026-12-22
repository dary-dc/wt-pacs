state: done
started: 2026-12-22 16:31 UTC
heartbeat: 2026-12-22 18:02 UTC
by: MAMC93ey
outputs: claude/window-follows-cwnd, ef631c40a, PR 651

## Resume

2026-12-22 17:38 UTC: 2026-12-22 19:05 UTC: 5M-loss 8 of 24 visits (794483056 has 5); runner in background commits all when done. Next: §Results, design.md T3 line, the cause row appended, ledger done.
2026-12-22 17:18 UTC: 2026-12-22 18:45 UTC: 5M-loss running (about 5 min an exact visit, ~70 min in all), rows committed when it lands; summary f29be3e59. Next: §Results on the page, design.md's line, the cause row appended.
2026-12-22 17:08 UTC: 2026-12-22 18:22 UTC: fast, 20M, 100M-deep rows pushed (c265b251a); amendment 1 f41755f9e (visit limit 900 s); 5M-loss running in background (~50 min), committed when it lands. 20M exact already fails the rule (W's ask during the fill 3.16 s against D's slowest 2.87 s): not adopted unless the page says otherwise. Next: summary, §Results, design.md line, the cause row appended.
2026-12-22 16:49 UTC: 2026-12-22 17:45 UTC: fast rows e415cae94, summary 9a6d998b5; 20M running, then 100M-deep and 5M-loss (background, each committed and pushed as it lands). Next: python3 lab/transport-waste/window_summary.py, verdict on the page.
2026-12-22 16:43 UTC: 2026-12-22 17:20 UTC: fast form's rows pushed. Running in background: 20M, 100M-deep, 5M-loss forms, each pushed as it lands (rows lab/transport-waste/rows/window-<form>.jsonl; runner scratch form.sh = FRESH=1 ROUNDS=6 SERIES=exact,view ARMS=L-on,L-cwnd TRACED= FILL_ASKS=2 FORM=<f> RELAY='<args>' node lab/transport-waste/run.mjs). Next: summary, verdict, the flip if adopted.
2026-12-22 16:34 UTC: 2026-12-22 17:00 UTC: page pre-registered at 8e63ccd9e on claude/window-follows-cwnd (rig copied caf573925). Next: builds (release + target/levers lab-levers), a smoke, then the counted runs: FRESH=1 ARMS=L-on,L-cwnd TRACED= FILL_ASKS=2 SERIES=exact,view per form (fast; RELAY '--rate-kbit 20000 --delay-ms 20'; '--rate-kbit 100000 --delay-ms 20 --queue-ms 750'; '--rate-kbit 5000 --delay-ms 20 --loss 1'), OUT=lab/transport-waste/rows/window-<form>.jsonl
2026-12-22 16:31 UTC: claimed. Next: the brief.

## Result

Not adopted; nothing in `server/` changes. `docs/transport/evidence/send-window-held.md` on `claude/window-follows-cwnd` (pre-registered at `8e63ccd9e`, results at `b8e653c71`), draft PR 651 into `claude/release-v0`; sections named by subject, not by row (CLAUDE.md §Names).
Measured: the product's downloader and `series-server` (lab-levers build), the default window (D) against the one that follows cwnd (W), interleaved, a fresh server a visit, 6 rounds, two synthetic `dbts_b1`-sized series, on four forms: loopback (0–7 % lost, MTU 1 452), 20 Mbit/s 40 ms (60–65 % lost by the relay's queue, MTU 1 200), 100 Mbit/s behind a 750 ms queue (0–1 %, round trips to 0.59 s), 5 Mbit/s with 1 % loss (2–38 %). No miss.
W held 3–9 MB less on seven of eight cells (D 11.3–18.5 MB, W 3.1–14.7), but failed the rule on three: a far ask during the fill +58 % on 20M exact (3.16 s against D's slowest 2.87), the fill +13 % on 5M-loss view, no saving on 100M-deep view (12.5 against 11.8–12.3). Asks before the fill equal everywhere.
Re-check of the loser (theory): the lever has no upper bound and is re-set once a frame (a 2.1 MB frame is four cwnds on 20M); the far ask's cause not attributed. Appended WINDOW-HELD-CAUSE and its review (`9fde8ffde`).
Limits: synthetic series, no decode or paint, headless Chromium on a 4-core container, a Python relay not a radio, one session at a time; no phone time.
Gate: `--quick` stops at prerequisites here (`wasm-pack` absent); comment budget, links, personal paths run alone and pass; CI's run is the gate.
For the owner: the server keeps 11–18 MB a reader where about one frame would do; the existing lab setting cut it but made a far jump on a slow lossy link a second slower, so the default stays and a cause row runs first. Nothing for you to decide yet.
