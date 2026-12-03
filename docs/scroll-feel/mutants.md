# SCROLL-FEEL's check, mutated

`node lab/scroll-feel/check.mjs --fill 0` against each break, 2026-12-03, headless Chromium in a cloud container
(software WebGL), the crafted series of `check.mjs` (one 16-bit grey frame 60 times), the decode floored at 135 ms.

| mutant | the break | the check |
| --- | --- | --- |
| M1 | `every` steps 2 slices | FAIL every keys, wheel, slider: steps up to 2, 15 of 30 |
| M2 | the label names the hand, not the paint | FAIL each mode: mid-scroll the label names 30 |
| M3 | `newest` walks the path | FAIL newest: paints not at the hand |
| M4 | `close` never skips | FAIL close wheel: 30 slices painted, steps up to 1 |
| M5 | `nearest` paints only the hand's frame | FAIL nearest keys: nothing but the hand's frame painted |
| M6 | `close` has no stop | FAIL close slider: painted 15,26,29,30 after the hand stopped on 30 |

Unmutated: `SCROLL-FEEL CHECK OK` at `--fill 0` and `--fill 1`; rows in `rows/`.
