state: done
started: 2026-12-06 22:06 UTC
heartbeat: 2026-12-06 22:22 UTC
by: 6d89nyDZ
outputs: claude/noise-q-preview 9e43e6f41, from main ab2cc0fb0 (commits 122aeb91a..9e43e6f41): docs/av1/noise-point.md §The rule judged at the screen's scale; lab/av1/metrics/screen_scale.py; rows lab/av1/metrics/rows/screen-scale-2026-12-06/; docs/lines/codecs.md. Nothing in the product, no PR (the brief names none), nothing merged.
## Resume
Done 2026-12-06 22:22 UTC. Nothing to resume. NOISE-Q-PREVIEW-REVIEW is next (a session that is not 6d89nyDZ). To rerun a cell: ingest/tools.sh;
OUT=lab/av1/data lab/av1/fetch_data.sh dbts_a1 dbts_b1 dbts_c1; lab/av1/.venv/bin/pip install --require-hashes -r lab/av1/profiles/requirements.txt;
lab/av1/.venv/bin/python lab/av1/metrics/screen_scale.py ingest/.build lab/av1/data/dbts_b1 OUT --q 8 (the rule's Q is always added).
## Result
1. Rule Q (noise-point.md §4 step 3, in-window sigma_min, G 8, x* 4.6359), measured: dbts_a1 6, dbts_b1 11, dbts_c1 7 (ladder 4, 8, 4;
   sigma_min equal to the 2026-11-21 values). Today's view is Q 8 everywhere.
2. Bytes at the rule's Q against Q 8: x1.88 (8.73 against 4.64 MB), x0.54 (12.50 against 23.21), x1.31 (8.19 against 6.24); v 0.129,
   0.116, 0.116 of the exact series. Every rule-Q cell holds the bar 1.03 in-window at full size (worst 0.93, 0.98, 0.94); Q 8 holds it too
   (1.02, 0.81, 1.00): the rule is conservative there; its step 4 (the next Q encoded and checked) not run.
3. Found: preview-vs-preview's e_N/sigma (1.74 full size, 0.95 phone, dbts_b1 Q 8) is over all samples; in-window the same frames read
   0.78 and 0.43. screen_scale.py reproduces the all-sample figures to the digit. Correction owed in preview-vs-preview.md §12 Q3 and §13.4.
4. Crossover (derived, §13.2's model): G_R (R beats V's decode) has no v in it, ~81 Mbit/s host and ~175 phone at the faster pack, if d_V
   does not move with Q (theory: it can only fall, moving G_R up; untimed). G_V falls 64.6 -> 34.8 Mbit/s on dbts_b1; wire-bound R/V
   1.18 -> 2.2 (pinned set) and 1.24 -> 2.2 (first picture). The level applies on a phone only on dbts_b1.
5. Screen scale (measured, painter's bilinear, two assumed screens): in-window ratio falls 15-53 % on shrunk cells, -19 to +0.4 % near
   shrink 1. Theory: not expressible as an x* on sigma (depends on the coded error's spectrum), so a per-screen encode search. A zoom
   never asks the exact frame (only the Lossless press does), so a screen-scale Q is seen at full size on zoom: dbts_b1 above Q 11 is
   the study's own failing cell. The full-size rule's Q holds on both screens with margin (worst 0.64-0.89 phone, 0.55-0.67 desktop):
   one Q a series, the full-size rule's, serves every screen and the zoom.
6. PCS cost (source, measured 2026-11-21): no sigma in the product (Q from --optimal-quality); the Rust port 0.0022-0.0033 CPU s/Mpx,
   ~0.4-0.8 s a series; the window still needed from the parser; the rule is a table lookup; step 4 one encode and decode more.
7. Proposal, not decision (Amendment 23): the full-size in-window rule with step 4, once the window is parsed; Q 8 stays until then.
   Owed: step 4 cells (dbts_a1 Q 7, dbts_b1 Q 12), d_V at the rule's Q, a reader's look at dbts_b1 Q 11.
Fixtures and limits: three DBT volumes of one dataset (systems A, C 12-bit as their 10-bit cut; B 10-bit); one encoder at the view's settings,
G 8 only; two screens assumed (1080x2100, 1920x1080, DPR 1), the painter's placement only; one 4-core cloud container; nothing timed;
no reader, no phone, no ultrasound (no x* for it). Mutant (each frame against its neighbour): worst 1.08 in-window, PSNR 39.4 against
49.9, caught. Checks: comment budget and link check green on the branch; the full gate not run (a lab script and docs, nothing in the product).

For the owner, in plain words. The noise rule picks, for each series, the coarsest AV1 quality at which the coding error stays below the
picture's own grain, measured where the window shows tissue. On our three DBT volumes it picks quality steps 6, 11 and 7 where the demo
uses 8 for everything. For the large 10-bit volume that halves the preview's bytes (23 to 12.5 MB) while its error stays just under the
grain; for the two 12-bit volumes it asks for 30 to 90 % more bytes, although step 8 already stays under the grain there: the rule is
cautious and its own confirm step, not run here, would likely bring them back to 7 or 8. On the question of judging by the screen: a
phone or desktop shrinks the picture, and the shrink hides the coding error more than the grain, so on the screen every one of these
previews has room to spare. But the viewer never fetches the exact frame on a zoom, only when you press Lossless, so a zoomed preview is
seen at full size; a quality chosen for the phone's screen would then show error above the grain. So one quality per series, chosen at
full size, is the one that works on every screen and on zoom. One thing to know: the earlier preview comparison's "1.74 at full size,
0.95 on the phone" measured the whole frame, background included, which makes the error look bigger than the rule's measure (0.78 and
0.43 for the same pictures). Nothing changes in the product. Owner decisions: none now; the rule-chosen quality is a proposal for after
the parser carries the window.
