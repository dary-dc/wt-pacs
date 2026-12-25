state: done
started: 2026-12-25 04:52 UTC
heartbeat: 2026-12-25 05:04 UTC
by: 3bLQLHv1
outputs: claude/list-unheld-trial, a209e6339, PR 856

## Resume

2026-12-25 05:03 UTC: tests 461d9a55d, 69b48bfb9; page corrected a209e6339; next: gate --brief log into ledger tree, scratch merge onto messages-by-metrics line-doc size, PR 856 body note, done
2026-12-25 05:01 UTC: B1 test 461d9a55d and m1 test pushed, each mutant caught; next: page docs/design/evidence/list-without-a-hold.md §3 §4 + owner paragraph corrected in place, then lines/transport, gate, PR 856 comment-free update, done
2026-12-25 04:59 UTC: B1 test pushed (mutant if(fill) caught); rows show twice-written frames are re-named after first copy handed on, not deliver's drop; next: m1 Rust test in server.rs, then page §3 §4 corrections (scratchpad less.py, twice.py derivations)
2026-12-25 04:53 UTC: claimed; on claude/list-unheld-trial ce02abf54; next: B1 test in client/transport/ts/test/run.ts, match r40 BURST I twice-written frames, page §3 §4 corrected, m1 test in link.rs
2026-12-25 04:52 UTC: claimed. Next: the brief.

## Result

Done on `claude/list-unheld-trial` (draft PR 856, into `claude/messages-by-metrics`): 461d9a55d, 69b48bfb9 and a209e6339.
(1) B1's test: in `client/transport/ts/test/run.ts`, a frame that a newer want drops before its head arrives is thrown away when it lands whole. The test fails on its mutant (`deliver` with `if (fill)`). Matching it to the rows (measured, `lab/want-message/twice.py`) shows this is not what happened. In all 18 frames I wrote twice (r40 BURST: 18, 23 and 28 in every visit; r150: 1 to 3 a visit), the copy the view got was the first one. The second write came 0.75–3.6 s after that copy landed (one at 70 ms). The server writes only frames a want names, so the I arm's page asked for each frame again after it had it. Which part of the page does that is not separated by these rows.
(2) The page is corrected in place (§3 table and *Correction*, §4, the owner's paragraph), and so is protocol-metrics' line. x counts against no arm. Derived: without the second copies, r40 BURST's sum is about 13.5 s, 1.16 × A*'s, still refuted. Its slowest step is within a margin a derivation cannot settle. That leaves 6 of 8 cells refuted, none on bytes. The verdict rests on RETURN's messages and r150's jump.
(3) No rerun was needed. (4) m1: a server test that a stopped frame leaves `OpenFrames` and is written again. It fails on its mutant (link.rs's stopped-branch `end` removed).
The gate stopped at its prerequisites: WASM pkg not built, wasm-pack not installed. The parts it runs were run by hand and passed (gate.log). CI did not run.
No fix row: the drop and the re-asking are on the I arm's lab-only path (`want`, `wantOnWire`), and the list is refuted.
For the owner: the list still loses to today's messages. One earlier complaint against it, images sent twice on quick bursts, was our test page asking again for images it already had, not the list. It no longer counts.
