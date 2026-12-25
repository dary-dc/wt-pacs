state: done
started: 2026-12-25 00:40 UTC
heartbeat: 2026-12-25 04:36 UTC
by: SrYfrwyh
outputs: claude/list-unheld-trial, ce02abf54, PR 856

## Resume

2026-12-25 04:24 UTC: 04:24 rows done, results and verdict pushed. Next: gate (what this container can run), the line-doc size check on the merge onto claude/messages-by-metrics, PR body, done.
2026-12-25 04:23 UTC: 04:23 counted rows 128 of 128 + small 32 of 32 pushed; run continuing. Resume: rerun §2's command with FIRST=<next round> RUNS=<rest> (a partial cell dropped and rerun), then the small one; then summary, verdict.
2026-12-25 04:01 UTC: 04:01 counted rows 128 of 128 + small 0 of 32 pushed; run continuing. Resume: rerun §2's command with FIRST=<next round> RUNS=<rest> (a partial cell dropped and rerun), then the small one; then summary, verdict.
2026-12-25 03:40 UTC: 03:40 counted rows 114 of 128 + small 0 of 32 pushed; run continuing. Resume: rerun §2's command with FIRST=<next round> RUNS=<rest> (a partial cell dropped and rerun), then the small one; then summary, verdict.
2026-12-25 03:20 UTC: 03:20 95 of 128 counted rows pushed; run continuing (round 2). Resume: rerun §2's command with FIRST=<next round> RUNS=<rest> (a partial cell dropped and rerun), then the small one; then summary, verdict.
2026-12-25 03:20 UTC: 03:20 counted rows 95 of 128 + small 0 of 32 pushed; run continuing. Resume: rerun §2's command with FIRST=<next round> RUNS=<rest> (a partial cell dropped and rerun), then the small one; then summary, verdict.
2026-12-25 03:20 UTC: 03:20 counted rows 95 of 128 + small 0 of 32 pushed; run continuing. Resume: rerun §2's command with FIRST=<next round> RUNS=<rest> (a partial cell dropped and rerun), then the small one; then summary, verdict.
2026-12-25 02:56 UTC: 02:56 counted rows 75 of 128 + small 0 of 32 pushed; run continuing. Resume: rerun §2's command with FIRST=<next round> RUNS=<rest> (a partial cell dropped and rerun), then the small one; then summary, verdict.
2026-12-25 02:34 UTC: 02:34 counted rows 56 of 128 + small 0 of 32 pushed; run continuing. Resume: rerun §2's command with FIRST=<next round> RUNS=<rest> (a partial cell dropped and rerun), then the small one; then summary, verdict.
2026-12-25 02:04 UTC: 02:04 28 counted rows (round 0 but r150 BURST) pushed; resumed: round 0 r150 BURST, then rounds 1-3, then small. Resume: if stopped, rerun §2's command with FIRST=<next round> RUNS=<rest> (a partial cell is dropped and rerun).
2026-12-25 02:03 UTC: 02:03 29 of 128 counted rows pushed. Resume: rerun the page's §2 command with FIRST=<next round> RUNS=<rest>, then the small-frame command; then summary, verdict.
2026-12-25 01:43 UTC: 01:43 draft PR 856 into claude/messages-by-metrics; counted run in progress. Resume: rerun the page's §2 command with FIRST=<next round> RUNS=<rest>, then the small-frame command; then summary, verdict.
2026-12-25 01:42 UTC: 01:42 counted run in progress, rows pushed as they land (lab/want-message/rows/unheld.jsonl). Resume: rerun the page's §2 command with FIRST=<next round> RUNS=<rest>, then the small-frame command; then summary, verdict.
2026-12-25 01:27 UTC: 01:27 protocol pushed at d2094590d (docs/design/evidence/list-without-a-hold.md); counted run started into lab/want-message/rows/unheld.jsonl (~90 min), then unheld-small.jsonl. Resume: if rows incomplete, rerun the page's §2 command with FIRST=<next round> RUNS=<rest>; then summary, verdict.
2026-12-25 01:11 UTC: 01:11 server lever --want-skips-open pushed (6a4228c4c + 1 restoring commit), 4 tests, 6 mutants caught. Next: run.mjs arms A,A*,A+,I, cells JUMP RETURN SCROLL BURST G8 + small fixture; pilot; pre-register docs/design/evidence/list-without-a-hold.md; counted run.
2026-12-25 00:43 UTC: 00:58 claimed; branch claude/list-unheld-trial from claude/messages-by-metrics (not yet pushed). Next: server lever --want-skips-open (lab-levers: walk skips frames finished and not yet acknowledged), run.mjs arms A,A*,A+,I and cells, pilot, pre-register docs/design/evidence/, counted run.
2026-12-25 00:40 UTC: claimed. Next: the brief.

## Result

Done 2026-12-25. `claude/list-unheld-trial` at `ce02abf54` (from `claude/messages-by-metrics` `d9b23a625`), draft PR 856 into `claude/messages-by-metrics`; not merged.
Built (lab only): `series-server --want-skips-open`, a want passes over frames written and not yet acknowledged whole, a started frame always finishes; 4 tests, 6 mutants caught. Arms A, A* (askDepth = D_min), A*+ (A* held as C+), I (C+'s page, the skipping server) in `lab/want-message/run.mjs`.
Protocol pushed at `d2094590d` (`docs/design/evidence/list-without-a-hold.md` §1–2) before the first counted row; 128 visits, 4 rounds interleaved, r40 and r150, JUMP RETURN SCROLL BURST (rows `4b1367263`); one VOID, none failed. Groups of 8 not run: the padded HTJ2K fixture cannot carry a coded group.
Measured: I refuted in 6 of 8 cells: x 1.084 on r40 BURST; 27 messages up against A's 20 on RETURN (both links); r150's jump 3.56 s against A*'s 1.88 s (its started bytes, inside §1's 4.8 s bound); r150 slowest steps 1.5–2.3 × the held arm's. Ties A and A* on r40 JUMP and SCROLL. Verdict: today's messages stay.
Fixtures and limits: one 4-core cloud container, headless Chromium, the relay at 20 Mbit/s with a 170-packet queue, overrun by every unheld arm on r150 (a median 66 000 datagrams dropped a visit) and on 25 of 64 r40 visits; no time is a phone's.
Also measured: A* halves a jump against A (0.90 vs 1.73 s at r40, 1.88 vs 3.54 s at r150), evidence for ASK-DEPTH-BY-LINK; A*'s D_min of 1 at r40 loses r40's slowest step to A (1.45–1.51 vs 0.85–0.99 s).
Not done: the small-frame cell (22 of 32 visits VOID by the relay's timing, and the 2.5 MB series is in hand before the first gesture): owed, and it cannot reverse the verdict. Gate: stops at its prerequisites here (no WASM build); `--parts lab` fails on the closed-arm patch as on the base; server tests pass with and without `lab-levers` (`docs/queue/LIST-UNHELD-TRIAL/`). CI did not run.
No fix row: the list is not in the product, so no reader pays; the depth gain is ASK-DEPTH-BY-LINK's, the drops PACE-IN-FOURS-CONTROLLER's. A stray `cargo fmt` reformatted 25 server files in `6a4228c4c`, undone in the next commit; and a 78 MB rows file sits in two early commits' history (the drops, since kept as bursts).
For the owner: we built your list as you asked, newest list only, nothing held back, a begun image always finished, and raced it against today's messages on the same test links. It won nowhere and lost in most places: when the reader jumps on the longer-delay link, the wanted image waits behind the ones the server had begun (3.6 s against 1.9 s), it sends more messages up, and on quick bursts it sent some images twice. So today's messages stay. Your call, only if you want to go on: let the server hold back what it begins (a small bound), which would shorten the jump but is the hold this trial set out to avoid.
