state: done
started: 2026-12-03 10:26 UTC
heartbeat: 2026-12-03 10:32 UTC
by: hnzL4Kpu
outputs: this file (the findings, ff6641356); claude/phone-run-2 79f18b77e (docs/lines/client.md: a dated line, one correction in place; docs only, gate not run)
## Resume
Done. Nothing left.
## Result
Rows read (*measured*, no new run): `claude/phone-run-2:docs/phone-rows/raw/2026-12-01/round2/` `out*/resources.jsonl` (per-load
RSS + swap of each Chrome process), `out*/adb/*.stat` (pids), `plan.json`, `beacon.jsonl`. Code read: `lab/devices/round.py`
(`advance`, `reads`), `lab/devices/round-page.js` (`viewSequence`, `cineRun`), `client/decode/frame-buffer.js`.
1. **When "after-k" is taken** (*derived*, round.py): `advance` calls `reads(k, "after")` while it holds load k's `/next?after=k`
   request, before answering, so load k's document is still live. Every snapshot is load k's own memory plus whatever earlier
   loads on that renderer left; none is the memory a load leaves behind.
2. **Holding the whole series costs both views the same** (*measured*, fresh renderer each load, budget 50 = all 50 frames):
   renderer RSS + swap, worker - page per pair: cell 3 median +7 MiB [-2, +29] on 1 516 MiB (32 pairs); cell W +54 [-144, +102]
   on 1 641 (16 pairs); the GPU process +2 and 0. **No worker memory cost when the series is held.**
3. **Cell M (a 16- or 24-frame window) holds 2-5x more than holding all 50** (*measured*, renderer RSS + swap): worker 15
   4 277 and 2 790, worker 30 3 207 and 3 735, page 30 7 095 and 6 185, page 15 7 591 and 5 035, against about 1 520 in cell 3.
   Theory (*derived* from code, the count *not recorded*): the cine plays the series for 10 s idle and 10 s busy, so a window
   under the series slides and each frame outside it is fetched and decoded into a new `SharedArrayBuffer`; V8 counts a shared
   backing store as 0 external memory (`docs/client/evidence/navigation-memory.md` §1, V8 `backing-store.h` quoted there), so
   frames the window drops wait for a collection nothing triggers. The beacon records no decode count after the fill, so how
   many frames a load decoded is not in the rows. The page loads' memory sits mostly in swap (RSS 367-943, swap 5.8-7.0 GB):
   cold, untouched pages, as dropped buffers would be (*theory*); the worker's mostly resident (RSS 2.4-2.7 GB).
4. **The order confound** (*measured*, pids): loads 96-99 on one renderer (pid 9243), 100-102 on another (25934, fresh at 100),
   103 on a fresh one (7521). Correction to VIEW-DECISION's "loads 100-103 on fresh renderers": only 100 and 103 opened one.
   Page loads came after worker loads, so the read's "worker - page -2.1 to -3.9 GB" is biased against the page, not the
   worker; the one pair with both loads first on a fresh renderer (100 worker 15: 2 790; 103 page 15: 5 035) still reads
   **-2 245 MiB**, n = 1. A worker cost hidden by the order would show as growth across worker loads; 96 -> 97 fell 1 070 MiB.
5. **The two kills** (*measured*): after loads 99 and 102, both page loads, the renderer at 7 591 and 6 185 MiB, the phone's
   swap used 9 313 and 7 695 MiB (3.1 GB before cell M), available 771 and 1 256 MiB. Why Android killed it is **not in the rows**:
   the logcat read after each load was taken before the kill and is cleared each load; no exit reason was read.
6. **Round 1's +1.45 GiB** (+1 452 at worker load 27, `navigation-memory.md` §1.1): **not reproduced and not explained**.
   Round 2's only worker-after-worker step on one renderer fell (96 -> 97, -1 070 MiB); its other rose +945 (100 -> 101,
   16 -> 24 frames held). Round 1 held the whole series with no window and followed two page loads, so its open explanations
   stand: the URL's view not proof of the code run; leftovers of loads 24-25; the snapshot's live load (item 1).
7. **For the release** (*derived*): `claude/eval-release` keeps `SharedArrayBuffer` frames and the 256 MiB window
   (`VIEW_MEMORY`), which is cell M's worker 15 on `dbts_b1`: on this phone one 70 s load with 20 s of cine ended at
   2.8-4.3 GB of renderer. A longer cine on a series over the window would hold more until a collection; not measured.
**The cell that separates them** (next round, the phone; about 25 min): cell M2, `dbts_b1-q8-g8` at budget 15 and 50, worker
and page, **a fresh renderer every load**, ABBA x4; arms: as now / cine off / `pixels: "transfer"` (`ArrayBuffer` frames,
`transferFrames`); each load records frames decoded after the fill and bytes allocated by `frameBuffer`; two snapshots, at the
load's end (live) and 5 s after `about:blank` (left behind); logcat kept whole, and Chrome's exit reasons read after the cell
(`adb shell dumpsys activity exit-info com.android.chrome`). Predictions (*theory*): budget 50 flat in every arm; budget 15
as now with cine on and near budget 50 with cine off or with `transfer`; if `transfer` does not flatten it, the
shared-buffer accounting is not the cause. Plus round 1's order (page, page, worker, worker, page, page) on one renderer
at budget 50, twice, live and left-behind snapshots: +1.45 GiB at the second worker load again, or not.
Fixtures and limits: one Android phone (7 073 MiB RAM, `deviceMemory` 8, GPU paint), round 2's rows of 2026-12-01 only,
`dbts_b1-q8-g8` (50 frames, 10-bit, AV1 Q 8, G 8; 812.5 MiB decoded), loopback through USB; cell M 2 loads an arm; cells 3
and W 32 and 16 pairs; RSS + swap from `/proc`, not PSS; no desktop memory read (cell D records none); no new run.
**In plain words.** The phone's huge memory numbers come from the memory cell's small window, not from the view worker.
When a load keeps the whole 50-frame series, both views use the same memory, about 1.5 GB, measured on 48 pairs. When it
keeps only 16 frames and then plays the series as a cine, it has to decode the frames outside the window again and again;
each decode makes a new shared buffer, and Chrome's JavaScript engine does not count shared buffers when deciding to clean
up, so the old ones pile up: 2.8 to 4.3 GB with the view worker, 5 to 7.6 GB with the old page view, which is what pushed
the phone into swap and got Chrome killed twice. The page view only looked worse partly because it always ran second, but
the one fair pair also says the page holds more. The release ships the view worker with that same window and those shared
buffers, so a long cine on a phone may grow memory the same way; one cell next round (fresh browser each load, cine on and
off, ordinary instead of shared buffers) tells us whether the shared buffers are the cause, which would point at the fix.
Owner decisions: none now; cell M2 is proposed for the next round's plan.
