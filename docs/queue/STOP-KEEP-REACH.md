state: done
started: 2026-12-22 18:43 UTC
heartbeat: 2026-12-22 20:10 UTC
by: mnWTpMo2
outputs: claude/stop-keep-reach c1f4a5123, PR 664

## Resume

2026-12-22 20:03 UTC: Results pushed 21fedf091: DROP by the letter, no effect shown pooled (22/48 vs 24/48); cap lands. Next: wasm build for the gate, gate --brief log to ledger, draft PR into claude/jump-wait, done
2026-12-22 19:53 UTC: Counted run in progress, 151 of 192 rows pushed at 38e3c3737. Next: summary.py, page §8 results, gate
2026-12-22 19:44 UTC: Counted run in progress, 103 of 192 rows pushed at 91c285460. Next: summary.py, page §8 results, gate
2026-12-22 19:35 UTC: Counted run in progress, 54 of 192 rows pushed at af48c9f2c. Next: summary.py, page §8 results, gate
2026-12-22 19:24 UTC: Smoke pushed 22a260c96. Counted run rounds 1-16 started 19:24 (~40 min), rows lab/jump-stop-viewer/rows/rows.jsonl; if lost, rerun from FIRST=<next round> per README, rows appended. Next: summary.py, page §8 results, gate (wasm pkg needs client/transport/wasm/build.sh)
2026-12-22 19:05 UTC: Page §8 pushed 819153f2f. Rig building: series-server built, dev cert made, demo-series.sh dbts_b1 fetching (1.3 GB so far), wasm-pack installing for the gate. Next: smoke round 0 then counted rounds 1-16 per lab/jump-stop-viewer/README.md
2026-12-22 18:48 UTC: Page §8 pushed (protocol before counted visits): 819153f2f. Building rig: cargo build series-server, scripts/demo-series.sh dbts_b1 (pip meson), gen_dev_cert; trees /tmp/jsv/{nostop,stop}. Next: smoke round 0 then counted rounds 1-16 per lab/jump-stop-viewer/README.md
2026-12-22 18:45 UTC: Option (1) pushed: claude/stop-keep-reach 1c52edcab (keepReach() caps the stop; test fails on parent c795c2248 and without wholeGroups). Next: set up the viewer rig (scripts/demo-series.sh, cargo build series-server) and write the page for option (2) before any counted run.
2026-12-22 18:43 UTC: claimed. Next: the brief.

## Result

Done 2026-12-22. `claude/stop-keep-reach` c1f4a5123, draft PR 664 into `claude/jump-wait`; page `docs/transport/evidence/a-jump-during-a-fill.md` §8.
(1) Lands: `keepReach()` caps the stop at the keep reach's whole groups; its test fails on the parent c795c2248 and without the groups (mutated).
(2) Measured (cloud container, 4 vCPU, headless Chromium, software decode; dbts_b1-q8-g8, 20 Mbit/s, 40 ms, no loss; 16 rounds, six arms interleaved; protocol pushed 819153f2f before the counted visits; 190 of 192 visits kept).
JUMP median / slow-mode count of 16: no stop 722/7, A/A 579/6, stop 1051/11 (nearby); wider: no stop 1241/11, stop 666/6, capped 664/5. SCROLL a tie in each preset.
By the rule's letter DROP (the stop worse under nearby); the reading: opposite signs in the two presets, pooled 22/48 with a stop vs 24/48 without (p 0.73), fast mode unchanged: no effect of the stop on the viewer's far jump shown. The rule's slow-mode floor (2) is below a binomial's spread at n 16, named on the page.
The cap changes nothing measurable here: at 20 Mbit/s the 10 s reach is the whole rest (predicted).
No fix row appended: the stop is not proposed for the viewer by the rule, and the slow mode every arm reaches is JUMP-SLOW-MODE's to diagnose.
Gate --quick red on check_personal_paths over lab/htj2k-transports/rows (runner paths), the same on the parent; later steps not reached; client tests, comment budget and links green by hand. Log: docs/queue/STOP-KEEP-REACH/gate.log.
In plain words: the "stop downloads the jump left behind" change makes no measurable difference to a far jump on the real viewer; about half of all jumps take a slow 1-2 s path with or without it.
Owner: keep the stop in PR 632 (its gain on the stand-in page) or remove it (none shown on the viewer).
