state: done
started: 2026-12-06 17:26 UTC
heartbeat: 2026-12-06 17:58 UTC
by: o6cHuH8Z
outputs: claude/fault-bench 70433f27c (from main ab2cc0fb0): lab/faultbench repaired and extended, rows in lab/faultbench/rows/2026-12-06/, docs/adr/exactness-in-production.md §8 "The fault bench's cells", a pointer in integrity-model.md §8, docs/lines/client.md; no PR, nothing merged; FAULT-BENCH-REVIEW appended
## Resume
Done. Gate: scripts/gate.sh --quick --no-browser stops at its prerequisites in this container (client/transport/wasm/pkg missing, no wasm-pack); the change is lab and docs only, and the comment budget passes. Next: FAULT-BENCH-REVIEW.
## Result (2026-12-06, Chromium 158 only, 2 rounds a cell)
1. The bench had rotted on main: every decoder crashed (decoder.js's new ./frame-buffer.js not linked), and fault.js used the codecs' old arguments, so sample faults would have flipped nothing (mutant: both read as exact). Repaired; no gate step runs it.
2. The October faults reproduce on today's decoder, all three paths; controls 6/6 exact everywhere.
3. Cell 1: a flipped coded byte decodes without error on every path; the frame check catches it and it is painted marked NOT EXACT, not withheld (prediction: withheld). Hashing the coded bytes first (not built) names "the bytes" before any decode.
4. Cell 2: a hang on damaged bytes fails by name at 20.13-20.17 s today; with the coded bytes hashed first, at 0.13-0.17 s (prediction held).
5. Cell 3: one digit of the slope, the window centre or the photometric interpretation paints a wrong picture with no mark and "exact 6" (held); bitsStored changes nothing painted (refuted); a damaged digest paints the right picture under NOT EXACT (refuted: marked, not withheld).
6. Cells 6 and 12: a refused frame is decoded once, withheld for the session and the canvas cleared, never asked again in 22 steps, fill and on demand (the 11-22 predictions of an endless re-ask and the previous frame's picture: refuted, fixed since). New: while a frame is owed, the canvas keeps the previous slice's picture under the new slice's number with no mark (20 s here, the two deadlines).
7. Not run: 4, 5, 7 (no seam inside the view worker: product code), 8, 10 (not built), 9 (SwiftShader rig not built), 11 (not the cloud's); Firefox absent.
Fixtures: six synthetic 160x160 16-bit HTJ2K frames, six AV1 golden payloads; no pair, no clinical series, no GPU, no phone, loopback.

For the owner: we deliberately broke frames on their way to the screen and watched what the viewer did. Damaged image bytes are always caught by the frame check, but the frame is then shown with a red NOT EXACT label rather than hidden; a decoder stuck on damaged bytes takes 20 seconds to give up, and checking the bytes before decoding would cut that to a fraction of a second. The two client defects found on paper in November are fixed in today's code: a frame that cannot be decoded is now blanked and never fetched again. What still slips through: a damaged display setting in the series description (brightness scale, window, black-is-white) draws a wrong picture with no warning, which a single digest over the description would catch. And while a slice has not arrived yet, the screen keeps the previous slice under the new slice's number, with nothing to say so; whether it should say "not ready" is your call.
