state: done
started: 2026-12-06 23:10 UTC
heartbeat: 2026-12-06 23:11 UTC
by: zRRYuVBR
outputs: findings in this file; nothing changed on claude/us-element (tip 34b2aefe1), nothing merged, no PR
## Resume
Done 2026-12-06 23:11 UTC. Nothing to resume. B1 closed, no blocker open: EXACT-SWAP-COMPARE's need on this row is met.
## Result
Reviewed `git diff 7239a0e08 34b2aefe1` on claude/us-element (ELEMENT-SEEK-DECODES-FIX, by w8PHBNmM), a session that wrote neither the row, its review nor the fix. **B1 closed; no blocker.**

* **Inputs at their source (S).** `preview-vs-preview.md` §13.1 on claude/preview-vs-preview (tip as fetched 12-06 23:10) reads verbatim "1 − 111.7 ÷ 207.1 = 0.461 on `dbts_b1`, 0.364 on `dbts_a1` and `dbts_c1`", labelled *derived* (the pixel basis, *theory* that the pack's saving is per pixel), `dbts_c1` interpolated, not measured: the fix labels both so. `docs/decode/hardware.md` §22.4 on claude/hardware-table: `output` at 2560 × 3328 = 114.8 ms, *measured*, headless Chromium 158 with SwiftShader, one 4-core container, synthetic frames: as cited.
* **Every DBT cell recomputed (D):** G 1 Chromium 6 × 36.5 = 219 ms, 6 × 111.7 = 670 ms → 0.22–0.67 s; Firefox 1 × → 37–112 ms; G 16 Chromium 13.5 × → 493–1 508 ms → 0.49–1.51 s; Firefox 8.5 × → 310–949 ms → 0.31–0.95 s; 57.4 × 0.636 = 36.5; high by 57.4 ÷ 36.5 = 1.57 and 207 ÷ 111.7 = 1.85 → "1.6–1.9×". All equal to the file.
* **Carried lines agree:** the paragraph under the table (37 ms, 112 ms named, the rest 0.22–1.51 s), the plain-prose paragraph, `docs/lines/codecs.md`'s 12-06 entry (0.22–1.51 s Chromium, 37 ms–0.95 s Firefox); each correction dated and keeping the old numbers. No other file on the branch carries 0.34–2.8 s (git grep at 34b2aefe1). `us-element.md` carries no DBT step number. The §3 heading nit fixed (21:46, `2f4dcac6e`).
* **Nothing else moved:** two files, the brief's lines only; the verdict (the element is no DBT step path on cost) unchanged and still holds at the lower numbers.
* **Nit (not fixed, outside the fix's lines):** `docs/lines/codecs.md` line 34 at 34b2aefe1 still reads "Unreviewed: ELEMENT-SEEK-DECODES-REVIEW owed." — the review and this re-review are done; the next row writing that line doc should say so.

Fixtures and limits: no run here; the DBT decode times are borrowed (one host class, software, upper bounds; `dbts_c1` interpolated); the step counts are ELEMENT-SEEK-DECODES' headless Chromium 158 / Firefox 155 counts on one synthetic 552 × 420 clip; nothing on a phone or a hardware decoder.

For the owner: the fix took out of the DBT table the time our own code spends copying each decoded frame into our layout, a copy the browser's video player never makes. I checked both numbers it now uses at the pages they come from and redid every cell: a DBT step in the player costs about 0.2 to 1.5 s in Chromium and 37 ms to 1 s in Firefox, as written. Nothing else in the branch changed, and the conclusion stands: the player is no way to step through DBT slices. The decision page on the exact frame can now be written. Owner decision: none.
