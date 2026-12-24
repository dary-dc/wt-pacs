state: done
started: 2026-12-24 05:35 UTC
heartbeat: 2026-12-24 06:02 UTC
by: oakDsEFm
outputs: claude/nearby-play-time, 219ebffd0, PR 809

## Resume

2026-12-24 06:01 UTC: 06:52 addendum's 24 rows pushed; outcome D (3 late runs a tree, none owed); next: addendum result, verdict, design.md line, line doc, PR 809 body, gate --quick
2026-12-24 05:44 UTC: 06:32 addendum campaign running (24 runs, started 06:31, into docs/client/evidence/raw/play-outruns-decode/g1-rerun.jsonl); if stalled: restart serve.sh /home/user/data/series dbts_b1 /home/user/release, then campaign.sh into a new rows file for the rounds missing; next: summary, addendum result, verdict, design.md line, line doc, PR 809 body
2026-12-24 05:41 UTC: 06:20 corrections at 7ee965f22, addendum protocol pushed at d15e0e358 (before any counted run); next: series ready (scratchpad setup.sh -> /home/user/data/series), serve.sh /home/user/data/series dbts_b1 /home/user/release, smoke run, then campaign.sh docs/client/evidence/raw/play-outruns-decode/g1-rerun.jsonl 12 g1 200 1
2026-12-24 05:36 UTC: 05:45 claimed; setup (data, coders, series-server, release worktree at /home/user/release) running by scratchpad setup.sh; next: B1/B2/M1/M2 doc corrections on claude/nearby-play-time, then the G 1 addendum pushed before its runs
2026-12-24 05:35 UTC: claimed. Next: the brief.

## Result

B1, B2, M1, M2, m1, m2 closed on `claude/nearby-play-time` (draft PR 809 into `claude/nearby-strip-design`, updated), page `docs/client/evidence/play-outruns-decode.md`.
B1: P3 refuted as written: frames 36 and 38 (release, G 8, 100 ms, 1 core, line 4 of the rows) were decoded behind, with 37–39 of their group ahead; the exception came after the data (`3af24714e`). Their chain needed them (no look-ahead coding; 32–39 on one decoder in order, 37 and 39 next and painted): outcome C's fix row declined.
B2: the four sentences corrected in place (verdict, Result, plain words, `design.md`). Addendum pre-registered at `d15e0e358`, then 24 counted runs (`release g1 200 1`, `branch g1 200 1`, 12 each, seeded, interleaved, none void), each cine tick's due against its fired time in the tap: outcome D. 3 late runs a tree (Fisher p = 0.68); no late step had its frame owed; every skip came after the clock fired a period late. The G 1 lateness is the one core's clock and thread, on both trees; nothing to fix.
M1: in the 48 runs outside 1 core at 100 ms, all 1 316 wants ascend ahead of the reader. When the reader overtakes, the want is `i, i+1, i−1, …` (both trees, G 1) or `i`, its group's frames below it, then the frames ahead (release, G 8). The owner's state was seen at 6–14 ticks of 40 in every 1-core 100 ms run, and in no other run (*derived*).
M2: the plain words give the owner's cause as consistent with these runs, not shown. The owner's own `refill_per_s` is what would show it.
Checked: `summary.py` on both row files; `summary_test.py` (3 tests, each new count mutated, all caught); comment budget ok; line doc 12 274 bytes on the merged tree.
Fixtures and limits: `dbts_b1` (50 frames of 2560×3328), loopback, every frame cached, software decode. The addendum's container is slower (2.10 GHz, decode 7.7–9.6 frames/s against a play of 5). One core stands in for a slow machine; no time here is a phone's.
Gate `--quick` stops at its prerequisites (no wasm-pack here). No product code changed.
For the owner: on a machine that decodes faster than the play, a play shown one picture at a time was sometimes late on the release and on the fix alike. Each time the picture was already decoded, and the viewer's own timer fired late on the overloaded processor, so nothing in the order needs fixing. The one fault found is the release's whole-group queue at groups of 8, which the fix awaiting review already removes. What is still owed is the decode rate on your own machine.
