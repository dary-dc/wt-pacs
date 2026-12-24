# SAFARI-BITMAP-HANDOFF-FIX-REVIEW: findings

2026-12-24, blind (this session, `wiFrySiY`, wrote none of the work: SAFARI-BITMAP-HANDOFF `h45S5hXB`, its review
`7CgWVWRF`, the fix `LX53W8rY`). Read: `claude/safari-bitmap-handoff` at `4836f5ec9` (draft PR 796 into
`claude/release-v0`), the fix's commits `f838f0608..4836f5ec9` on top of the reviewed `6468c938e`, against the fix's
brief in `docs/queue-measure-2026-12-22.md`, §Reviews there, and `docs/queue/SAFARI-BITMAP-HANDOFF-REVIEW/findings.md`.
`claude/release-v0`'s tip `8d8f81d40` is in the branch: the merged tree is the branch.

**No blocker.** M1 and m1–m3 closed. Not merged: the owner chooses form A (`82eddc317`) or form B (the tip).

## What was checked, and how

Fixtures and limits: Chromium 141 headless on SwiftShader in a 4-core cloud container, no GPU, no Safari; the paint
check's generated frames (`client/paint/README.md` §Frames). Nothing here reads a Safari screen.

* **Nothing outside the findings changed** (git): nine files, each named by the brief: `check.html`, `check.mjs` and
  `README.md` (M1); `paint-worker.js` two comments only (m3); `bitmap-hand-off.md` §7–§9 and `design.md`'s line (M1's
  wording, m1, m2); `round_test.py` new (m1); `gate.sh` the paint step's label only; `docs/lines/client.md` one line
  for the change and three trims for its size. No product code changed but the two comments.
* **The check rerun** (*measured*, `node client/paint/check.mjs --zoom1`): 276 of 276 cells equal the reference, on
  both paths at DPR 1 and 2, the probes on both paths and the engine probe hold. Log: `gate.log` stops at the gate's
  prerequisites (no WASM client in this container), as the fix's did; no CI run exists on `4836f5ec9`.
* **The mutants rerun** (`check.mjs mutants`, `mutants.log`): line for line the fix's log; against the reviewed
  `6468c938e`, run here the same way, the only difference is the new line "the transferred canvas not resized: caught
  on the bitmap hand-off". The one survivor, the viewport's bound, is the base's.
* **The new mutant redone by hand** (`by-hand.log`): `paint`'s loop `[canvas, screen]` → `[canvas]` in
  `paint-worker.js` makes `check.mjs --zoom1` exit 1, every hand-off cell failing "shown at 300 × 150, painted at
  100 × 72" (138 of 276 ok: the transferred path's). So the gate's own step catches it, not only the mutant list.
* **m1 recomputed**: `round_test.py handoff-cost handoff-b handoff` prints the review's numbers to the digit (§6 cine
  +6.5 ms p 0.036 and +2.8 ms p 0.010, step +2.5 ms p 0.026 and +1.9 ms p 0.143; §7's 3-round arms p 0.40–1.0; §5's
  p 0.198–1.0); §7 says *derived* and "corrected 2026-12-24" in place, the old words quoted. m2 said as owed to the
  next run (it needs one), as the brief allows. m3: no number in `holdsAtRead`'s comment; `show`'s pointer is §7–§8.
* **Comment budget** ok; every line doc within 12 288 bytes (`client.md` 12 284).

## Findings

**m1. The hand-off's cells read the handed bitmap; the screen canvas's size is what the guard adds** (*measured*,
`by-hand.log`). With `check.html`'s size guard off (`if (false) throw`) and the resize mutant in, all 276 cells pass:
`createImageBitmap` of the `bitmaprenderer` canvas gives the handed bitmap at its own size (*derived* from that), so
the pixel comparison reads the bitmap handed to the screen canvas, and the explicit size equality is what catches a
screen canvas left at another size. The check is right and catches the mutant; what is overstated is two sentences:
`bitmap-hand-off.md` §9 / `design.md` "read from the shown canvas", and §9's owner paragraph "our paint test reads the
screen's picture". Better: "the bitmap handed to the screen canvas, and that canvas's size". Wording only: by the
file's rules a minor for the end-of-file gathering, no fix row.

**n1. The cell check no longer goes through `Painter`** (the worker's message path, its `read`): it calls `start` and
`paint` in the page. The fix's result says so, and the viewer check (`lab/viewer/check-view.js`) still reads through
the controller; noted for scope, nothing to do.

## For the owner

The fix does what the review asked: our paint test now runs every exact picture on both paths, and breaking the
Safari path's resize on purpose fails the test that runs on every push; every number the fix added comes back the same
when recomputed. One wording point for the later tidy-up: on the Safari path the test reads the picture handed to the
screen and checks the screen's size, which together are what Safari would show; the page says "reads the screen's
picture", a little more than that. Your choice is unchanged: form B (the tip) or form A (`82eddc317`), and whether the
restore stays.
