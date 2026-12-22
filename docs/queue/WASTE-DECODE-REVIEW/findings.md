# WASTE-DECODE-REVIEW: findings

Blind review (§Reviews of `docs/queue-measure-2026-12-22.md`) of WASTE-DECODE: page `docs/queue/WASTE-DECODE/page.md`
(theory `181b3ea3e`, results `f1d35ee0a`), rows and harness `claude/waste-decode` at `c1991bcc0`. The reviewer wrote none
of it. Read 2026-12-22 16:25–16:35 UTC. Nothing reproduced here: every number below is recomputed from the committed rows
with a script of the reviewer's own (not `summary.py`), or read from the code at `claude/release-v0` `822bfd511`.

## Verdict

No blocker. The page's two wastes and their fix rows stand: PAINT-REUSE-FIX and IDLE-DECODERS-FIX may start.
One new finding gets its row (F1), and the `dbts_b1` column is narrower than the page says (M1).

**ready to merge: `claude/waste-decode`, `c1991bcc0`** (lab harness, rows, one line-doc entry; not merged by this row).

## Checked and holding

| check | result |
| --- | --- |
| page before the first counted run | theory commit 15:35 UTC; the counter check's row at 15:51:46, the first counted row at 15:52:07; the results commits only add §Results (diff `181b3ea3e..f1d35ee0a` touches nothing above it) |
| rows are what the page says | 12 rows in `rows.jsonl` (3 a cell, every one with its first picture), 18 in `rows-indexed.jsonl` (7 misses named, cells re-run as `r4`, `r5`), seeds as stated |
| every table cell recomputed | decodes, switches, frame uploads, `texStorage2D`, table uploads, `createTexture`, window passes, decoders alive, WASM bytes held, view worker's held bytes: all equal the page's medians and ranges |
| one copy of S into xxh3, one coded copy into OpenJPH (P3, P4) | measured by calls, not bytes: 250 `wasm<-js` sets a decode on `dbts_a1` (⌈4 076 940 ÷ 16 384⌉ = 249 xxh3 chunks + 1 codestream) and 1 041 on `dbts_b1` (17 039 360 ÷ 16 384 = 1 040 + 1), every round |
| decoded twice (`rows-indexed.jsonl`, `dbts_b1`) | 23–30, 24–30 and 19–30: 8, 7, 12 frames; only slice 29 shown again; 21–23 decodes of frames never shown; as the page says |
| counter check | the mutant row counts 84 uploads for 42 switches and 42 copies out for 21 decodes on one decoder: doubled, as stated |
| table and textures rebuilt each switch | `client/paint/paint-worker.js` `upload` deletes and re-makes `source` and `picture` whenever `same` is false; `paint` calls `windowPass` whenever `fresh`, and `windowPass` always calls `windowTable` and re-makes `tableTex` |
| idle decoders | `downloader.js` `cfg.decoders = min(3, hardwareConcurrency)`, none terminated before the session ends; the AV1 pair's rows show the exact series' decoder alive with 4.3 MB and no decode |
| branch hygiene | `comment_budget.sh` ok, `check_personal_paths.sh` ok, `check_links.py` 3 unresolved, the same 3 on `claude/release-v0`; `docs/lines/client.md` 12 282 bytes |

## Findings

**F1 (new, product; read from the rows, not reproduced): on `dbts_b1` the fill stops short of its window after the
reader scrolls back.** In 4 of the 6 `dbts_b1` runs that went the whole session (`rows.jsonl` r0, r1;
`rows-indexed.jsonl` r0, r2) the last progress event reads `have` 11 (10) of `total` 15, the last decode reaches a
decoder 4.3–4.7 s before the counters are read and none follows, and the view worker holds 15 S, its whole budget. In
`rows-indexed.jsonl` r0 the frames decoded on the way back are 34 down to 23; 19–22, inside the window the reader came
back to, are not decoded again though the downloader had cached all 50 (`cached` 50). In r4 the fill reaches 15 of 15
and decodes 19–22 again. The progress event is sent only when a frame arrives (`controller.js` `#arrived`), and every
last decode here comes after the last key press, so the figure is the window's at that time — but that is inferred from
timestamps, not shown. Action: FILL-STOPS-SHORT and its review, appended to §Rows.

**M1 (the page, `dbts_b1`): the session that ran is not the page's session, and its counts were read before the fill
ended.** `count.mjs`'s two waits read `__waste.progress`, which holds the last progress event: right after `End` it
still reads the window before the jump, full, so "wait for the fill to end" passes at once on `dbts_b1`; the second
wait (`shown.at(-1) === total − 1`, slice 14 of 50) passes at once in `rows.jsonl` r2, where the forward scroll had shown
only to 14, so that round scrolled back with no fill after the jump (51 decodes, 24 shown, slice 49 never shown, 7.8 s
from its first decode to its row), and in the other rounds the 10 s timeout did the waiting. With F1, the `dbts_b1` decode count
(57, 51–58) is a lower bound of the session the page describes: the round whose fill completed is the 62 (1.24). The
page's verdict (needed, by the window rule) does not change; its text "once the fill has ended nothing is owed" does
not hold for `dbts_b1` in 4 of 6 runs. The 95.2 MB is unaffected: a WASM memory only grows. `dbts_a1`'s waits are
sound (its `total` is 56 and the jump's slice is 55). The harness's waits are fixed by FILL-STOPS-SHORT's first step (they read the view,
not the last event); the page carries a dated correction from this review.

**m1.** The page does not mark each prediction P1–P9 hit or missed; all hit by the rows (P2 by the indexed set), but
the queue's rule asks for each cell against its prediction.

**m2.** The `decodes` row's floor reads "frames held + evicted frames shown again" (51 on `dbts_b1`) while its ratio
is counted ÷ N (1.14–1.24); against the stated floor it is 1.12–1.22. The page's own paragraph explains the difference
(frames decoded again as the window ahead, not shown); the cell should say which.

**m3.** Copies are counted only through `TypedArray.prototype.set` of 4 KiB or more and buffers only through the
`ArrayBuffer` constructor: a copy by `slice` or a typed-array constructor would go unseen. The page's "0 copies"
between decoder and view worker rests on the transfer and the view worker's held bytes (1.0 S a frame), which bound
held copies but not passing ones. Named as a limit, no count changed.

**m4.** The `sent decode` bytes the rows hold are the transferred buffers' lengths, 6–42 KB a decode above the
codestream on these fixtures, so "coded bytes into a decoder's heap ÷ coded" is 1.0 by calls (above), not to the byte
from the rows.

## In plain words

The decode-and-paint count is right: every number on the page comes back from its raw rows, and the two wastes it
found — the painter rebuilding a colour table and textures it already had on every slice change, and idle decoders
holding memory after the study is loaded — are real in the code. Its larger study (`dbts_b1`, too big to hold whole)
was read a little early: the measuring script waited on a stale figure, and in most runs the viewer had not finished
loading the slices around the reader when the counts were taken. That looks like the viewer stopping four slices short
after the reader scrolls back, which nobody had seen; a new row checks it on the real viewer and fixes it if it is so.
