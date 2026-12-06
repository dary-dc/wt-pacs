state: done
started: 2026-12-06 15:37 UTC
heartbeat: 2026-12-06 15:41 UTC
by: nittmS5v
outputs: findings here; the blocker's fix on claude/page-cell-level 07ab58eda (docs only: non-cine-series.md §11, design.md's line, docs/lines/client.md); nothing merged, no PR
## Resume
Done 2026-12-06 15:41 UTC. Nothing to resume. Owed by a later row: S1 to S3 below (not blockers; no fix row appended, the brief names none).
## Result
1. **Every ratio and count of §11 re-derived from the rows** (one-frame and four-view, paired by round, the round trip subtracted
   as §11 does): all match to the digit; `summary.mjs` reproduces both committed summaries; bytes 26.2–26.6 % (level 1) and
   7.0–7.4 % (level 2) re-derived from the variants files.
2. **One blocker, fixed here (B1)**: §11 called W a fit to its own wire and decode while W runs 0.21/0.20/0.23 s over it (M, per
   row: arrival 0.13–0.18 s late, decode 0.15–0.17 s, not 0.1), then charged that same cost to L as the shortfall. Net of it,
   L's excess is about +0.4 s at 5 Mbit/s and within ±0.05 s at 20 and 50 (D). So the second support of the theory ("grows in
   bytes with the rate") fails, and design.md stated the theory ("by delivery order") as the cause. Corrected in place.
3. The verdict stands: level 1 refuted as stated at 5 Mbit/s (×0.344 against ×0.26–0.29), the picture 2.3–2.9× sooner, the exact
   frame no later. The settling cell is right (rest asked after the prefix) with a per-stream byte trace added; its prediction
   corrected from ×0.26–0.27 to ×0.29 at 5 Mbit/s.
4. Mutants of `summary.mjs`, both killed: void rows kept (n = 10 at 50 Mbit/s against the 9 counted); pairing shifted by a round
   (ranges move, 9/10 against 8/10).
5. Fixture substitution stated and bounded on coded size only (4.80 against 4.81 MB a frame); how many pixels changed is not measured.
   Both arms ran on `3d9e25c4e` (verified: the parent of `9cc11ddfe`, which removed the layer preview), interleaved by round: fair.

## Blocker (fixed)

* **B1, a fixed cost charged to one arm.** See Result 2. Fix `07ab58eda`: §11's paragraph rewritten with W's and L's excess
  side by side (D, from M rows), the 5 Mbit/s residue labelled unmeasured with the two candidate causes, the settling cell's
  prediction corrected; §11's *What it changes* and design.md's line no longer give delivery order as the cause.

## Should-fix (not done here)

* **S1, a failed attempt in the counted rows.** `links.jsonl` opens with six round-0 rows carrying
  "Failed to execute 'postMessage' on 'Worker'", 0 frames, not void. `summary.mjs` drops them silently (`r.frames`), prints
  "0 failed", and counts them in "VOID, dropped: 1 of 66"; the README names only the separate smoke file. The README should say
  what they are, and §11's "one visit of 66" read "of 60 counted".
* **S2, a row name in `docs/`.** §11's lead names the queue row; CLAUDE.md §Names keeps row names in the work ledger.
* **S3, the probe says more than it read.** "reads back exact" is one sample (the last) of 13.6 M; "a frame of 4097 rows paints
  here" is a texture uploaded and read, not the product's painter; `probes.mjs` labels its 50 µm config "5928x4728" while it
  asks 4728 wide by 5928 high (§11's 4728 × 5928 is the call's order).

## Nit

* N1: the table and the first-picture ratios subtract the round trip; "all four on screen ×0.27/0.28/0.31" and the "×-sooner"
  figures do not (net of it: ×0.27/0.28/0.30). Say which, once.

## Scope

Blind review: this session ran none of PAGE-CELL-LEVEL. Read `claude/page-cell-level` `ab2cc0fb0..94f3d529d` (§11, §4's
correction, design.md's line, `probes.mjs`, the raw folder) against `lab/av1/decode/resolution-level/raw/level1-2026-12-06/`.
Nothing re-run in a browser: the rows are re-derived, `summary.mjs` re-run on them, two mutants run. Fixtures as the row's:
`ffdm_d` version 2 (four 3328 × 4096 12-bit views of one earlier 70 µm detector), a 4-core x86 cloud host without a GPU, headless
Chromium 158, software decode, fixed-rate relay links of 5/20/50 Mbit/s and 40 ms, no loss; nothing here is a phone's, nothing
claimed above 50 Mbit/s.

## For the owner

The run asked whether a phone-sized exact picture of a mammogram (level 1, a quarter of the bytes) shows up much sooner than the
whole frame. It does: 2.3 to 2.9 times sooner on these links, and the full exact frame arrives no later. It was predicted to be
even faster at 5 Mbit/s, and the run blamed the gap on both parts of the frame being sent at once. Re-reading the rows, part of
that gap is a fixed cost of about 0.2 s that the whole frame pays too (getting the bytes started, and a decode slower than
assumed), so it is not the level's fault. What remains is about 0.4 s at 5 Mbit/s only, and its cause is not known yet; the
pages now say that instead of naming one. Nothing changes in the product: today's client has no path for this picture, and
whether to build one stays your question.
