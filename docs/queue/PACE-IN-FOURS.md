state: done
started: 2026-12-25 00:15 UTC
heartbeat: 2026-12-25 00:54 UTC
by: TqR4WKJp
outputs: claude/pace-in-fours, f626ee558, PR 850

## Resume

2026-12-25 00:51 UTC: results pushed (want-on-the-wire.md §Why ... fours, rows 2e77798b4), PR 850 draft into claude/messages-by-metrics, line doc updated; next: append PACE-IN-FOURS-CONTROLLER + review to queue-measure-2026-12-22.md, scratch-merge gate, done
2026-12-25 00:43 UTC: rows landing in lab/want-message/rows/fours.jsonl (11 of 16 at 00:43, pushed); next: fours.py verdict in want-on-the-wire.md, fix row if ours (design.md item: bbr overflows a 150 ms queue; bbr-bound option)
2026-12-25 00:30 UTC: protocol pushed at 6fb61c4c1 (want-on-the-wire.md §Why today's messages land in fours); counted run started 00:40 (16 visits ~25 min) into lab/want-message/rows/fours.jsonl; next: commit rows, write lab/want-message/fours.py, verdict. Resume: if rows incomplete, rerun with FIRST=<next round> RUNS=<rest>
2026-12-25 00:16 UTC: branch claude/pace-in-fours at dbcd9ef18 pushed; building series-server lab-levers; next: add landing times + session path + ask-written log to lab/want-message/run.mjs, pre-register in want-on-the-wire.md, then run A,A+ r150 RETURN 4 rounds + A r40
2026-12-25 00:15 UTC: claimed. Next: the brief.

## Result

Done 2026-12-25. `claude/pace-in-fours` at `f626ee558` (merged with `claude/messages-by-metrics` `d9b23a625`), draft PR 850 into `claude/messages-by-metrics`.
Lab code only: `lab/want-message/run.mjs` now records each frame's landing in the page, each step's start, the server's `ask written` and `session path` lines and the relay's drops; `lab/want-message/fours.py` reads them.
Protocol pre-registered at `6fb61c4c1` (`docs/transport/evidence/want-on-the-wire.md` §Why today's messages land in fours) before the 16 counted visits (rows `2e77798b4`: A, A+ on r150 and r40, RETURN, 4 rounds interleaved; one 4-vCPU cloud container, the trial's rig, none failed or VOID).
Fours reproduced on 2 of 3 tests: A on r150 has a four in 4 of 4 visits and A+ no slow step, but the three steps after a four reach a median 651 ms against the 600 ms bound, so by the rule no cause is named.
Measured: the fill is ruled out (all 8 slow frames had their own ask). In A, the asks for frames 15–18 are written within 0.31 s and frame 15 lands 3.2–3.4 s after its ask, with the other three within 0.9–1.5 s; in A+ it lands alone in 1.2–1.6 s. The relay drops 2 200–2 600 server datagrams a second in A (about three in five), about 900 in A+ (0.47 of A's a visit). On r40, with no drop, four asks in quinn at once land in order 0.89 s apart.
Loss (L) fits every row but is not separated from the browser's flow control (F); theory: under these drops the reader's stream waits on its lost data and quinn sends the next asks' data meanwhile.
Appended: PACE-IN-FOURS-CONTROLLER (the same visits under `--congestion bbr-bound` beside `bbr`, which separates L from F) and its review.
Gate: the full gate stops at its prerequisites here (no WASM client build; nothing installed); `--parts lab --quick --no-browser` fails at "each closed arm's patch still applies", and fails the same way on the base `d9b23a625`; comment budget, line-doc size and links pass, links with the base's 3 unresolved only (`docs/queue/PACE-IN-FOURS/`).
For the owner: on the slower test link the image the reader waits for arrives together with the next three, about 2.5 s late, instead of first. Not the fill. Most likely our server's default sending (`bbr`) overruns the link, so more than half its packets are dropped, and the link carries the other images while the first one waits for its resends. The test fell just short of the bar set in advance, so the next row runs the same test with the server's gentler setting to settle it. Nothing to decide yet; it feeds your open `bbr` against `bbr-bound` question.
