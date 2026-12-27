state: done
started: 2026-12-27 06:14 UTC
heartbeat: 2026-12-27 09:04 UTC
by: g6TgQfAQ
outputs: claude/ios-page-heights, 5a86a3a21, PR 1056

## Resume

2026-12-27 09:02 UTC: still waiting on run 52070117254 at 09:02
2026-12-27 08:43 UTC: still waiting on run 52070117254 at 08:43
2026-12-27 08:24 UTC: still waiting on run 52070117254 at 08:24
2026-12-27 08:04 UTC: still waiting on run 52070117254 at 08:04
2026-12-27 07:45 UTC: still waiting on run 52070117254 at 07:45
2026-12-27 07:26 UTC: still waiting on run 52070117254 at 07:26 (ios job in progress)
2026-12-27 07:07 UTC: waiting on counted run 52070117254 (ios job, started ~06:45; the last such run took ~2 h); gate log dcf65b309 on ledger; next: artifact into lab/page-whole/rows/ios-heights-loop-fix-52070117254, tally (scratchpad tally.py), results section, PR body, line doc, done
2026-12-27 06:44 UTC: late.rows cbfa73011 on ledger; gate --parts lab,native running (wasm-pack absent: product part not runnable; page check steps run by hand, rows 136a80a61); counted run 52070117254 ios job in progress; next: wait on it, download artifact into lab/page-whole/rows/ios-heights-loop-fix-52070117254, results section, PR 1056 body, line doc
2026-12-27 06:40 UTC: page-check rows 136a80a61 pushed; counted run 52070117254 started; next: late.mjs css x3 fix vs 956fa267d, then wait on the run (HOST_WAIT not needed: CI)
2026-12-27 06:32 UTC: page check round 1 done (fix 12/12 pass; parent 7 fail with the loop error); round 2 running; next: rows into lab/page-whole/rows, push (starts the counted run), late.mjs
2026-12-27 06:24 UTC: fix 63b7f8726 + pre-registration 366c0838e + m1-m3 pushed; page check fix/parent interleaved running locally (scratchpad pagecheck.sh); next: commit its rows under lab/page-whole/rows (starts the counted ios-page-heights run), late.mjs 3x, wait on the run
2026-12-27 06:20 UTC: fix (b) rAF pushed on claude/ios-page-heights 63b7f8726; B1 reproduced on parent 7 of 8 check.mjs steps; next: interleaved fix/parent page-check rows, late.mjs 3x, then pre-register and run ios-page-heights.yml
2026-12-27 06:14 UTC: claimed; on claude/ios-page-heights at 520e2c68f; next: reproduce B1 with check.mjs --cine/--phones (ts), pick option (b) rAF unless it fails
2026-12-27 06:14 UTC: claimed. Next: the brief.

## Result

B1 closed by option (b): `makeRoom` writes `--bar`/`--counts` in the next animation frame, not in their observer's callback (`client/viewer/viewer.js`, 2 + / 1 −, `63b7f8726`). (a), the canvas in CSS flow, would rewrite the absolute layout `--base`/`--edge` place seven elements by (structural, not taken); (c) leaves a CSS-only inset change unobserved.
Page check (*measured*, headless Chromium, grey-16 ×3, ts client, interleaved, 2 rounds, the 12 `run_check.sh` steps this container runs; the wasm client's 2 need wasm-pack, absent): fix 24 of 24 pass; `83f93b4a3` 10 of 24, the loop error in 7 steps each round (`lab/page-whole/rows/page-check-loop-error.rows`).
`late.mjs` (CSS-only change 300 ms after start, 390×760, dpr 1): the fix's last size sent is the canvas's box 3 of 3; `956fa267d` 0 of 3 (`docs/queue/IOS-PAGE-TWO-HEIGHTS-FIX/late.rows`).
iOS run 52070117254 at `136a80a61`, pre-registered at `366c0838e` (iOS 18.6 simulator, iPhone 16, Xcode 16.4, dbts_a1 56 frames, `fill`, behaviour only): fix 12 of 12 at 1179×2277, `innerHeight` 852; page parent 4 of 12 at 2556; shell parent 12 of 12 at 1998; 56 of 56 exact, no error, all 36. Two stray runs (52068137771, 52085355091) cancelled, not counted.
m1–m3 corrected in the evidence page (m1 recomputed from the rows: 63–702 ms after DOMContentLoaded); m4 kept (the observer's first call re-sends the start size, 7 of 12 fix visits; (b) does not remove it); m5 not taken.
Gate: `--quick --parts lab,native` green (log in this folder); the product part not runnable (wasm-pack); viewer unit tests and comment budget pass; CI does not gate PRs into this base.
In plain words: the page's iPhone height fix had tripped our own browser check, because it changed the layout at a moment the browser disallows; the bar's height is now set one frame later, the check passes, and the iPhone simulator again opened at the same, right height every time.
