state: done
started: 2026-12-07 03:10 UTC
heartbeat: 2026-12-07 03:18 UTC
by: CpHpoPgf
outputs: findings in this file; claude/revisit-cost 621130bb0 docs/lines/client.md (one sentence: fix reviewed, no blocker). Nothing else changed; no PR (none named), nothing merged, no fix row (no blocker).
## Resume
Done 2026-12-07 03:18 UTC. Nothing to resume. Next: none for this line until the owner's phone round (revisit-cost.md §3's command).
## Result
Read: `git diff c975d790a ef6d4321a` on claude/revisit-cost whole (decodes.mjs, refs.py, revisit-cost.md §4.1-4.4 and §4.3.1, docs/lines/client.md, the eleven rows files); av1-webcodecs.js for m4. Only the files the fix named changed; the product untouched. Labels: measured headless (M), sources/code (S).
Fixtures and limits of this review's runs: the lab's headless count (50 frames, the product's FrameStore, wantFrom and downloader.js, stand-in transport and decoders, one tick a decode: decodes, not milliseconds; one walk, settled and one-tick scrolls, one rocking); synthetic testsrc2 streams, 256 x 256 grey, through this container's ffmpeg libaom; one 4-core cloud container, Node 22.23.5. Nothing here speaks for a phone, a real series or a hardware decoder.
Each finding of DECODER-STATE-REUSE-REVIEW:
* B1 closed (M). The four new rows re-run byte-identical: `W=15`, `W=15 GS=4`, `W=20 GS=8`, `W=40 GS=16 node lab/revisit-cost/decodes.mjs OUT`, jsonl and summaries (per move 3, 4, 8; per visit 6, 32, 48, and 8 at W 15 G 8). The 59-cell sweep (W = G..3G at G 4, 8, 16, the summary's across-a-visit line) re-made identical; its claims hold: zero only at W 24 G 8 and every G 16 budget of 32 or 48, 2 to 84 elsewhere, none while the reader waited. BUDGET=12 GS=8 rebuilds the waiting row (10). §4.2's two cells, §4.3's two sentences and §4.4 item 2 are corrected in place, old text quoted, dated; the scope names every W and G run.
* m1 closed (M): the six recorded mutants re-made by hand, each stopped by the check the row file names.
* m2 closed (M): the visit-wide count cuts a chain at its decoder's next key; read correct.
* m3 closed (M): the command in refs.py's header re-makes both reference rows identical (G 8 and 16).
* m4 closed (S): av1-webcodecs.js 100-101 flushes on STALL_MS, as the text now says.
* n1 closed: no row name left in revisit-cost.md, decodes.mjs or refs.py.
* Comment budget ok. Gate not run (lab only; the fix's own run stopped at the missing transport wasm in the cloud).
New, minor, no fix row (no blocker):
* r1 (M): asReference's other two conditions are unchecked: dropping `!held.has(e.index)` moves W 20 G 8's per-move count 4 to 6, dropping `held.has(d.index)` to 529, and the built checks pass both. A case each would kill them.
* r2: §4.4 item 2 lists the zeros as "G 16 with a budget of 48"; §4.3.1, the sweep and the line say 32 or 48 (17 cells at budget 32 read 0).
* r3: decodes-sweep-2026-12-07.txt carries no command; record it as refs.py's now is.
* Nit: `e.index <= d.index` in referencesInVisit is an equivalent mutant (dropping it leaves W 20 G 8 unchanged): a decoder's chain only moves forward between keys (decoderFor). Not a defect.
Verdict: no blocker; the fix holds. The direction stands: no shipping decoder takes a decoded picture back; where the window cuts a group, reuse would spare background decodes only.
For the owner: the earlier report said reusing pictures already in memory could never help; the fix corrected that, because memory drops frames one at a time and often keeps half a group, so the decoder redoes a few frames it already has. I re-ran every new count, the 59-size sweep and the reference reading from scratch and got the same numbers to the byte. The answer for you is unchanged: neither the browser's decoder nor ours can take a finished picture back, and even with a modified decoder the saving is background work, never time you wait for a slice. Three small wording and checking gaps are noted; nothing for you to decide.
Owner decision: none.
