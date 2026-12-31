state: done
started: 2026-12-31 20:08 UTC
heartbeat: 2026-12-31 20:52 UTC
by: vYYB9wnS
outputs: claude/ordered-list-trial 44aaa7deb7, PR 1109, docs/queue/ORDERED-LIST-TRIAL/page.md

## Resume

2026-12-31 20:50 UTC: rerun stopped by its rule after round 205 (T-cubic VOID 17/18); results §6, §5, plain prose, line doc pushed at 40abbb4576. Next: gate --quick --brief, PR 1109 body, page copy to ledger, done.
2026-12-31 20:47 UTC: rerun running, rounds 200-204 in; rows pushed at dc1a4d5e7f. Resume as below.
2026-12-31 20:28 UTC: rerun running, rounds 200-201 in, T-cubic VOID 6 of 6 so far; rows pushed at f542a86de1. Resume as the line below.
2026-12-31 20:17 UTC: rerun running from round 200 (started 20:17), rows into lab/want-message/rows/against-today-cubic.jsonl; a smoke visit (round 900, uncounted, scratch) ran T-cubic FLICK 759 ms not VOID. Resume: rebuild per setup (wasm target, wasm-pack, fetch_openjph, wasm+ts build.sh, cargo build --release -p series-server -p pack-series in both trees), gen_dev_cert.sh, fixtures by series.mjs+pack-series into target/fx/{dbts,small} (small: FRAMES=600 FRAME_BYTES=50000 SIDE=400), FX absolute; then the rerun with FIRST=<next round>
2026-12-31 20:11 UTC: protocol §6 and m1,m3,m4,m5 (m2 in §4) pushed at cc51ca84de on claude/ordered-list-trial. Next: build both trees (/tmp/wt-today at 8f4e57e668), fixtures in target/fx, then TODAY=/tmp/wt-today FX=target/fx OUT=lab/want-message/rows/against-today-cubic.jsonl lab/want-message/against-today-rerun.sh (FIRST=<next round> to resume)
2026-12-31 20:08 UTC: claimed. Next: the brief.

## Result

Done, the stop rule fired as written: the controller check on FLICK is **not measured** and the verdict is **provisional** on it. `claude/ordered-list-trial` `44aaa7deb7`, PR 1109 updated, the ledger page copied again.
* Protocol (§6 of `docs/transport/evidence/list-against-today.md`: cells, stop rule, predictions) pushed at `cc51ca84de` 20:11 UTC, before the first rerun row (20:18).
* B1 (measured): rounds 200–205 at c725 (T-cubic, D-cubic; FLICK, OPEN-SCROLL, SMALL) and f20 SMALL (T, TS, D), 54 visits in `rows/against-today-cubic.jsonl`, read by `against_today.py` into `against-today-cubic.txt`. T-cubic VOID in 17 of 18 visits (relay p99 lateness median 1.53 ms, 0.66–2.74; D-cubic's 0.86). The relay cannot carry today's Cubic queue at c725. No cell reached 6 counted pairs (f20 SMALL VOID 11 of 18 too). Sensitivity, VOID visits back (derived, not a claim): FLICK D-cubic − T-cubic −343 ms [−353, −337] over 6 pairs.
* m1–m5 in place: the first one-in-ten rule would have claimed nothing at c725 or f20, plus the VOID-back sensitivity; SMALL's 2 and 4 pairs marked short; T named as the release with the trial's flags (its default is `bbr`); the amendment's push time 02:51:00; prediction 2 held on the means and on every step after the first two. §5, the plain-prose paragraph and the transport line doc say provisional.
* Fixtures and limits as the trial's: headless Chromium, the Python relay's simulated links, padded `dbts_b1` and 600 × 50 kB, one 4-core cloud container, no phone.
* Gate `--quick --brief`: red at `check_links.py` on 5 unresolved paths, the same 5 at `b867763911` before this row (two in this page's old text, three in other docs); the steps after it did not run. Log: `docs/queue/ORDERED-LIST-TRIAL-FIX/gate.log`.
* Why no fix row: the brief's stop rule hands this to the owner. The FIX-REVIEW comes next.
Owner's decision: either accept the verdict as provisional on the flick under Cubic, or have the check rerun on a relay that keeps up with a 725 ms Cubic queue (for example, a kernel link emulator rather than the Python relay).
