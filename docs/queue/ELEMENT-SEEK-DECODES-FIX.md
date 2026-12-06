state: done
started: 2026-12-06 23:06 UTC
heartbeat: 2026-12-06 23:07 UTC
by: w8PHBNmM
outputs: claude/us-element 34b2aefe1 (from 7239a0e08); not merged, no PR
## Resume
Done 2026-12-06 23:07 UTC. Nothing to resume. Next: ELEMENT-SEEK-DECODES-FIX-REVIEW (`git diff 7239a0e08 34b2aefe1` on claude/us-element). (The claim's `by:` read bc421256 in error; this session is w8PHBNmM.)
## Result
B1 closed in place, each change dated 2026-12-06. Docs only; the gate not run (no code touched).

* `element-step.md` §3.2, DBT row: decode a frame without our copy out of the decoder. `dbts_b1` 111.7 ms (`preview-vs-preview.md` §13.1 on claude/preview-vs-preview, verbatim "1 − 111.7 ÷ 207.1 = 0.461 on `dbts_b1`", derived there; checked at its source), an upper bound since the faster pack is still inside it; agrees with a software `output` at 2560 × 3328, 114.8 ms (`docs/decode/hardware.md` §22.4 on claude/hardware-table, measured, synthetic, checked at its source). `dbts_c1` 57.4 × (1 − 0.364) = 36.5 ms (derived, §13.1's interpolated share). Cells (derived, serial decodes): G 1 Chromium 6 × → 0.22–0.67 s, Firefox 1 × → 37–112 ms; G 16 mean Chromium 13.5 × → 0.49–1.51 s, Firefox 8.5 × → 0.31–0.95 s. Equal to the review's re-derivation.
* The paragraph under the table: Firefox G 1 on `dbts_b1` (112 ms) named; the rest 0.22–1.51 s. A dated correction paragraph keeps the old numbers and says why they were high.
* The plain-prose paragraph: the DBT step's cost stated, corrected in place.
* `docs/lines/codecs.md` 2026-12-06 entry: 0.22–1.51 s Chromium, 37 ms–0.95 s Firefox, the old 0.34–2.8 s kept as corrected.
* `us-element.md` §1 carries no DBT number: unchanged.
* Nit: §3's heading reads 21:46 UTC (commit `2f4dcac6e`), corrected from 21:55.

Fixtures and limits: no new run. The DBT decode times are borrowed: one host class, software, and upper bounds; `dbts_c1`'s is interpolated, not measured; nothing on a phone or a hardware decoder.

For the owner: the table that priced stepping a DBT slice in the browser's own video player charged the player for a copy our code makes when it takes each frame out of the decoder; the player never makes that copy. Taking it out, a step costs about 0.2 to 1.5 s in Chromium and 37 ms to 1 s in Firefox, instead of up to 2.8 s. The conclusion stands: the player is no way to step DBT. Owner decision: none.
