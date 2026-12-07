state: done
started: 2026-12-07 02:47 UTC
heartbeat: 2026-12-07 03:02 UTC
by: L7GBTzck
outputs: claude/revisit-cost ef6d4321a (from c975d790a): lab/revisit-cost/decodes.mjs counts across a visit and while the reader waited, seven built checks (9b7118eac, 70ea3118d); refs.py's stream command; rows decodes-w15-g1-8-16, -w15-g4, -w20-g8, -w40-g16 (jsonl and summaries), decodes-sweep, decodes-counter-mutants, decodes-budget12-waiting, all 2026-12-07; revisit-cost.md §4.1-4.4 corrected in place and §4.3.1 (ad20129e4, ec7a9ec96); docs/lines/client.md. Nothing in the product; no PR (none asked); not merged.
## Resume
Done 2026-12-07 03:02 UTC. Nothing to resume. Next: DECODER-STATE-REUSE-FIX-REVIEW (another session).
## Result
Labels: measured headless (M), derived (D), sources (S). Each finding of DECODER-STATE-REUSE-REVIEW:
1. B1 (M): the review's cells reproduce within a move (W 20 G 8: 4, W 15 G 4: 3, W 40 G 16: 8). Across a visit they are larger: 32, 6, 48, and 8 at the old W 15 G 8 (in the rocking: 16 and 17 held, 18-23 evicted, the decoder re-runs 16, 17). Sweep W = G..3G at G 4, 8, 16 (59 cells): every budget that is not a whole number of groups gives 2 to 84; zero only at W 24 G 8 and G 16 with budget 32 or 48; whole budgets 8 and 12 at G 4 and 16 at G 8 give 12, 4, 8 in the rocking. None fell while the reader waited in any cell; the same field reads 10 with the lab's budget cut to 12, so it can. §4.2's two cells, §4.3's two sentences and §4.4 item 2 corrected in place, old text quoted, dated; §4.3.1 holds the table and sweep; the scope names every W and G run.
2. m1 (M): checks for the group and order tests added; six mutants of the two counters, each stopped by a built check (rows/decodes-counter-mutants-2026-12-07.txt).
3. m2 (M): a visit-wide count, chains cut at the decoder's next key; it found the 8 the per-move count missed.
4. m3: the ffmpeg command in refs.py's header; both rows files re-made byte-identical here (ffmpeg 6.1.1, libaom 3.8.2).
5. m4 (S, code): "never inside one" now says "except when a frame is not out within STALL_MS, an error path" (av1-webcodecs.js send).
6. n1: no row name left in docs/ or the lab file; the element points at element-step.md §3.
Gate: scripts/gate.sh --quick --no-browser stops at its prerequisites (transport_wasm_bg.wasm missing in this container), as for the row before; comment budget ok. Fixtures and limits: the lab's headless model, 50 frames, stand-in transport and decoders, one tick a decode, one walk, settled and one-tick scrolls and one rocking; decodes, not milliseconds; nothing for a phone, a real series or a hardware decoder.
For the owner: the first report said reusing pictures the memory already holds could never help, because the memory always keeps whole groups of frames. That was wrong: the memory drops one frame at a time, so it often holds half a group, and then the decoder redoes frames it already has on its way to the missing ones. Counted over whole visits, reuse would spare a few to a few dozen of those background decodes in most memory sizes, and in none of the cases tried would it have made you wait less for the slice you asked for. The main answer stands: neither the browser's decoder nor ours can take a finished picture back, so this would need a modified decoder, and the gain is background work only.
Owner decision: none.
