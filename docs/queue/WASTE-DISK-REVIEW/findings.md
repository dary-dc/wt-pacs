# WASTE-DISK-REVIEW: findings

Blind review (this session wrote none of WASTE-DISK) by §Reviews of `docs/queue-measure-2026-12-22.md`, 2026-12-22.
Reviewed: `docs/queue/WASTE-DISK/page.md` (ledger, `dfda6ca9e`), `claude/waste-disk` at `b11678b9c` (harness
`lab/waste-disk/count.mjs`, rows `rows.jsonl`, `rows-stop-5s.jsonl`, one line in `docs/lines/codecs.md`).

## Checks

| check | how | verdict |
| --- | --- | --- |
| page pushed before the first counted run | GitHub's activity log of both refs: page `c40cae002` reached `claude/work-ledger` 15:36:26 UTC; the branch was created at the harness `9c2291a62` 15:36:22, rows `eb27d9b4e` pushed 15:38:25 (measured: push times, not commit dates). `git diff c40cae002 dfda6ca9e` touches only lines after §Limits: decision, floor, predictions and limits unchanged | holds |
| rows are what the page says | 60 rows = 2 fixtures × 2 caches × 5 gestures × 3 rounds; units and gestures in `lab/order.mjs` order; `rows.jsonl` carries no `settle_ms`, so it is the 0.4 s harness at `9c2291a62` (identical at `eb27d9b4e`); the 5 s stop rows are labelled an added check | holds |
| numbers recomputed from the rows | my own script over both files: every cell of §Predictions and of the table (stop ratios 1.29–2.30 / 1.06–1.60 / 1.67–2.17, got 50–56 / 6, never got 3–73 / 4–7, after close 1–66 and 0–36, 10.8 MB = 66 × 164 000 B, prefix 7 420 = 7 404 + 16 and 1 259, ×3.07 / ×4.14, 8 + 1 calls at open, 29 / 23 `fadvise64`, 201 / 25 jump reads, `io_uring_setup` 0, `clone*` ≤ 1) | holds, but m1 and m4 |
| the code claim | `forward` (`server/src/transport/server.rs:527`) maps `Ok(None)` to `Break` with no ask; `steps` polls `plan.next(\|\| asks.try_recv().ok())`, so a closed channel reads as no ask while a fill has a next frame; `websocket.rs` `next_fod` returns `Ok(None)` on the client's Close; `docs/WIRE.md` *A goodbye is not an error* | holds (read) |
| reproduced | the same harness rebuilt here at `b11678b9c` (release, `--features series-server/lab-levers`), 3 rounds, same host class (4-vCPU cloud container, kernel 6.18, loopback, one session at a time); raw rows `rerun.jsonl` beside this file. Every open, fill and scroll cell gives the original's counts; jump the same frame reads (201 / 25). Stop: read after the close 1–46 frames (s164k), 2–5 (s2500k); frame bytes read ÷ got 1.06–2.17 | holds: the waste reproduces |
| claims inside the fixtures | synthetic bundles, WebSocket only, one session at a time, counted not timed; the QUIC path labelled theory; no saturation claim | holds |
| any arm below its best | warm is the deploy's `--root`; miss is the store's own lever (no eviction); the stop's close is the downloader's own `close` | none found |
| outside the brief | the branch changes `lab/waste-disk/` and one line in `docs/lines/codecs.md`; nothing in `server/`, `client/`, `common/` | holds |
| the fix row | GOODBYE-ENDS-FILL's options, ruling-out check, mutated test and interleaved stop counts follow from the code read above | right |

No blocker.

## Minor

* **m1** The page says frames read *before* the close and never received were 0–7 (the link's queue). That holds for
  `rows.jsonl`; its own `rows-stop-5s.jsonl` gives 0–28 (s164k warm round 1: 29 never got, 1 after the close; miss
  round 0: 56, 36), my rerun 0–9. The split between before and after the close varies run to run; the sum is what
  a fix of both areas would save. Correct the range in place; the hand-off to WASTE-TRANSPORT and SENT-BYTES stands.
* **m2** "Every warm and miss cell but stop gave the same count in all three rounds": in my rerun s164k miss jump
  advised 30 times in rounds 1 and 2 (29 in the original); the jump's advice depends on where the fill stood. No claim rests on it.
* **m3** The rows are per-session tallies; the strace traces were deleted with the temp directory (`KEEP` unset), so
  the tally (`tally` in `count.mjs`) can be re-read, not recomputed from raw calls. I read it and found it right; a
  rerun with `KEEP=1` would keep the traces.
* **m4** The floor names thread hops and allocations a frame; the table counts neither (`strace -ff` writes a file a
  thread, so hops were countable; allocations need a heap profiler). The ring reader, one of the readers the product
  can pick, is not reached (P7, named in §Limits); the table could say so in its own row.
* **n1** The gate did not run (`docs/queue/WASTE-DISK/gate.log`: the WASM package missing); the change is a lab script
  and rows, `scripts/comment_budget.sh lab/waste-disk/count.mjs` passes here. `docs/lines/codecs.md`'s new line states
  a result, where CLAUDE.md keeps line docs to the work; `mmap` "0–4 a session" is 0–7 in the 5 s rows (a longer window).

ready to merge: claude/waste-disk, b11678b9c

## In plain words

The disk study was done in the right order (its predictions were published before it counted anything, and were not
edited afterwards), its numbers come out of its own rows, and running it again here gives the same picture: for one
reader the server's disk side does about the least it can, except that when a reader leaves in the middle of a fill
over the WebSocket the server keeps reading and sending frames nobody will get, tens of frames for a CT-sized series.
That is real, it comes from the line of code the study names, and the queued one-line fix is the right next step.
The small corrections above (one range stated too narrowly, a few counts it promised but did not take) change no
conclusion. Everything here is synthetic series, one session at a time, on a cloud container, counted and not timed.
