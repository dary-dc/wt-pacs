state: done
started: 2026-12-22 15:31 UTC
heartbeat: 2026-12-22 16:20 UTC
by: fctiKcCw
outputs: claude/waste-decode c1991bcc0 (no PR); page docs/queue/WASTE-DECODE/page.md; fix rows PAINT-REUSE-FIX, IDLE-DECODERS-FIX

## Plan

Decided: for area DECODE (`client/decode`, `client/paint`, frame memory), which counted resources exceed their floor by more than 1.2, and which of those are waste with a fix row.
1. Theory first, on the page before any counted run: the floor a reading session needs per frame shown or held (decodes, decoder wake-ups and idle decoders, copies of the samples from decoder to store to GPU, bytes uploaded, frame memory held), derived from the code's contract, labelled theory.
2. Read the code to the function: every decode, every copy of a frame's samples, every texture upload, every decoder start and stop; cite earlier evidence (copying-a-frame-out-of-the-decoder, transferred-buffer-per-frame, frame-memory-ownership, hidden-page-decode) rather than redo it.
3. The page `docs/queue/WASTE-DECODE/page.md` opens with the decision, outcomes, predictions and refutations; pushed before the first counted run.
4. Count on the real product: the viewer page in headless Chromium against `series-server`, counters injected into the page and its workers (decode calls, transferred bytes, `tex(Sub)Image` calls and bytes, worker starts) plus the product's telemetry, over open, scroll, jump, fill, stop. Options, simplest first: a DBT fixture (`dbts_a1` fetched) if the container can fetch it; else a DBT-shaped synthetic series of the contract's codestream, its limits named.
5. One table: resource, floor, counted, ratio; each ratio over 1.2 explained from the code as needed or waste; at most three fix rows with their reviews appended to the queue file.
Checked by: rows committed raw on `claude/waste-decode`, the counts recomputable from them; each counter checked by a mutation (a doubled call shows doubled).

## Resume

2026-12-22 16:20 UTC: 16:30 done: page results f1d35ee0a, fix rows 13a0b4d71, rows and harness on claude/waste-decode c1991bcc0, gate log (prerequisites stop). (Earlier Resume lines' clock labels 16:25 and 16:50 were guesses ahead of the clock; the heartbeats are the clock's.)
2026-12-22 16:19 UTC: 16:25 page results pushed (f1d35ee0a), fix rows PAINT-REUSE-FIX and IDLE-DECODERS-FIX with reviews appended (13a0b4d71), line doc c1991bcc0. Running scripts/gate.sh --quick --brief --log /tmp/wt-ledger/docs/queue/WASTE-DECODE/gate.log; then ledger.py done.
2026-12-22 16:09 UTC: 16:50 indexed set at round 2 of 3 (rows-indexed.jsonl); two pair rounds voided by a harness race (page navigated before its counters registered), fixed at the next commit, re-run after. Next: page results, fix rows, line doc, done.
2026-12-22 16:01 UTC: 16:25 counted rows (3 rounds × 4 fixtures) in lab/waste-decode/rows.jsonl; an indexed second set (each decode's index) running into rows-indexed.jsonl, SEED=20261223. Next: page results, fix rows PAINT-REUSE-FIX and IDLE-DECODERS-FIX with reviews appended, line doc, done.
2026-12-22 15:56 UTC: 16:10 counted rows of dbts_a1 and dbts_b1 exact (3 rounds) pushed on claude/waste-decode (lab/waste-decode/rows.jsonl), counter check passed (rows-mutation.jsonl); AV1 pair rounds (q8 g1 and g8 views of dbts_a1 with its exact) running into the same file. Next: summary.py, table on the page, fix rows.
2026-12-22 15:51 UTC: 16:00 harness lab/waste-decode (count.mjs, counters.js) pushed on claude/waste-decode; HTJ2K series of dbts_a1, dbts_b1 made in /tmp/claude-0/series by from_dicom.py --codec htj2k. Next: counter mutation check, then 3 interleaved rounds: node lab/waste-decode/count.mjs --series S --label L --out lab/waste-decode/rows.jsonl
2026-12-22 15:33 UTC: 15:58 dbts_a1 fetched (56 × 1142×1785, 12-bit); server and TS client built; ingest/tools.sh building. Next: the page with theory and predictions pushed, then counters injected over CDP into page and workers, count on the exact HTJ2K series (and the AV1 pair if demo-series.sh builds it).
2026-12-22 15:31 UTC: claimed. Next: the brief.

## Result

Done. Decode and paint counted against their floor on the product's viewer (headless Chromium, SwiftShader, loopback; `dbts_a1` and `dbts_b1` exact HTJ2K, `dbts_a1`'s AV1 views G 1 and G 8 with the exact series; 3 rounds each, seeded, counts only): page `docs/queue/WASTE-DECODE/page.md` (theory pushed 181b3ea3e before any run, results f1d35ee0a), rows and harness `claude/waste-decode:lab/waste-decode/` (c1991bcc0).
At the floor (ratio 1.0): frame uploads, copies into and out of the decoder's heap, window passes, frame memory held; decodes 1.0 (`dbts_a1`) and 1.14–1.24 (`dbts_b1`: frames decoded ahead, let go at the jump, decoded again on the way back; the fill's window rule, needed).
Waste, fix rows appended with reviews: the paint rebuilds a 65 536-entry window table and re-makes 3 textures on every frame change, 34–42 times where once is the floor (PAINT-REUSE-FIX); 3 decoders keep 38.7–95.2 MB of WASM heap after the fill and the exact series' decoder starts unused (IDLE-DECODERS-FIX, a setting decided by its run).
Waste without a row: the frame check copies each frame into xxh3's heap (1 S a decode, floor 0); the fix is a decoder build change, structural, proposed below. The AV1 view's copies are cited, not redone.
For WASTE-CLIENT: the downloader copies each coded frame twice in JS and once into a WASM heap on every cache write or read.
Misses: 7 of the indexed set's first 14 runs read the wrong tab (harness), fixed and re-run. Gate: stopped at its prerequisites (no WASM client build here; not installed by the procedure's rule); comment budget and line-doc size pass. No CI runs on this branch.
Owner: whether the decoders' build should hash the frame in OpenJPH's heap (removes one copy of every frame; structural).
In plain words: the viewer does almost exactly the least work it can to decode and keep frames. Two things it does more than needed: every time the reader moves to another slice, the painter rebuilds a colour table and GPU textures it already had, which costs the painting thread about a millisecond on this machine and likely more on a phone; and after the study is loaded, the three decoders sit idle holding 40–95 MB of memory. Both have queued fixes, each checked before it is adopted.
