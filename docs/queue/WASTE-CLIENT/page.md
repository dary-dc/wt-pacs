# The client's waste: what one reading session makes `client/transport`, `client/view` and `client/viewer` do, against the least it needs

Row WASTE-CLIENT, `docs/queue-measure-2026-12-22.md` §The waste brief, area CLIENT. Written 2026-12-22 15:37 UTC by the
row's session, **pushed before the first counted run**. Harness and fixture: `lab/waste-client/` on `claude/waste-client`
at `c17bfbb2e` (from `claude/release-v0` `822bfd511`).

## The decision

For each resource below: is what the product does within 1.2× of the least the session needs? Each outcome:

* **≤ 1.2×:** nothing to do; the row says so.
* **> 1.2×, needed:** the rule or decision that needs it is cited (`docs/client/design.md` §Rules, §Decided, or an
  evidence file); nothing to do unless the citation is wrong.
* **> 1.2×, waste:** the function that does it is named. It gets a **fix row and its review** (at most three in this
  area) when the fix is clear and the waste is material: at least one whole copy of every frame's bytes, or at least
  5 % of that thread's busy CPU samples, or a wake-up while the reader is still. Below that, the result says why not.
  A fix row adopts its change only by an interleaved run against its parent.

## The session (one visit, then a reopen of the same profile)

Headless Chromium on `?telemetry=1`, the TS client, the default preset (*nearby*), the series below, served by
`series-server` and `server/dev-server.py` on the loopback as `client/viewer/check.mjs` serves them:
**open** (wait for the first picture and 10 % of the fill), **scroll** (30 steps of `ArrowDown`, 40 ms apart),
**jump** (`End`, frame 599), **fill** (until the view's progress has the whole window), **stop** (5 s still).
Then the same tab sequence again on the same profile (**reopen**: the persistent cache warm). Five rounds, each a
fresh profile. No arms: one build, so nothing to interleave; the rounds show how far a count moves with timing.

**How it is counted, the product unchanged.** Every page and worker target paused at its first instruction over CDP
(auto-attach, flattened), then: `lab/waste-client/probe.js` wraps `postMessage` (by `kind`, transferred bytes, a
want's indices), typed-array `slice`/`set` and `ArrayBuffer.slice` of 4 KiB or more, `setTimeout`/`setInterval` (set,
fired), the OPFS calls and `fetch`, each by the first product frame on its stack; V8's precise coverage counts each
function's calls (an `async` function counts each resumption, so only synchronous functions' counts are read as
calls); the CPU profiler samples every 200 µs (read as shares between functions on this machine, never as a phone's
time); `performance.measureUserAgentSpecificMemory()` after the stop; the product's own telemetry panel text.
A probe's own cost is not in any count.

## Fixture and its limits

600 frames, 512 × 512, 12 bits in 16, MONOCHROME2, lossless HTJ2K (OpenJPH 0.31.0, the project's profile), CT-like
synthetic content (`lab/scripts/gen_frame_pnm.py` mode `ct`), mean 263 584 B a frame, 158.2 MB, XXH3 digests:
`lab/waste-client/make_series.sh`. So the memory window binds (256 MiB / 512 KiB = 512 frames < 600). Limits: one
series shape; the loopback (no loss, no reordering, no link limit: the wire never binds, so frames the link would
have made wait are not seen); a 4-core cloud container (3 decoders); Chromium 159 headless; no WASM client, no AV1
view, no optimal-quality pair (no exact series), no level series, no other preset; behaviour and counts only.

## Theory: the floor, per resource, for this session

N = 600 frames, W = 512 the window, S = 30 steps; cold unless marked.

| # | resource | floor (theory) | why that floor |
| --- | --- | --- | --- |
| R1 | frames on the wire | distinct frames ever wanted: 600 (reopen: 0) | each once; one let go comes back from the cache |
| R2 | bytes on the wire (received, the link's counter) | Σ their coded bytes, 158.2 MB (reopen: 0) | |
| R3 | decodes | frames entering the held set (`FrameStore.put` calls) | a frame let go is decoded again only when wanted again |
| R4 | wants view worker → downloader | one per distinct miss list; indices carried: the misses | the store sends misses only |
| R5 | messages between workers a frame | 4: `decode`, `frame`, `done`, `ack` | the ownership rule: the ack moves the owner |
| R6 | JS copies of a frame's coded bytes, downloader | 1: the cache's copy (the bytes go to a decoder by transfer) | BYOB is off by default (open owner decision, `docs/CLIENTS.md` §Reading a frame whole) |
| R7 | hash passes over coded bytes | 1 at write; reopen 1 at read | decided 2026-10-11 (the cache read's re-check stays) |
| R8 | want orders computed (`wantOrder`) | one per want change: S + 2 | the order moves only when the reader does |
| R9 | the downloader's want passes (`serveKept`, `serveWant`) | one per want change plus one per frame landed or read | each landing can free a decoder |
| R10 | timers set, downloader | one deadline a dispatch, one stall watch a run or ask | |
| R11 | wake-ups while still (5 s after the fill) | 0 | nothing is owed |
| R12 | memory held after the stop | W × 512 KiB = 256 MiB decoded, plus the downloader's little | the window |
| R13 | OPFS writes / reads | 600 writes cold, 600 reads reopen | the cache keeps coded bytes |

## Predictions, before the run, and what refutes each

An uncounted smoke run of this harness on this fixture (1 round, about 15:35 UTC, to make the harness work) preceded this
page; the predictions are from the code and that smoke, and are said so.

* R1, R2, R3, R12, R13 within 1.05×. Refuted by any above 1.2×.
* R4: one want for the whole scroll (the store's dedup), one after the jump. Refuted by a want a step.
* R5: 5 a frame, the fifth `cached` (`downloader.js` `toCache`, telemetry counters and the strip only): 1.25×,
  explained, below the materiality bar.
* R6: 4 copies cold: the default reader's assembly (`session.js` `take`, owner decision open), the cache's copy
  (`downloader.js` `dispatch`, needed), the cache's file assembly (`cache.js` `store`, **waste**: bytes and digest can
  be two writes), the hash's copy into WASM (`decode/xxh3.js` `update`, needed by R7's decision). Refuted if the file
  assembly is not a whole copy a frame.
* R8: ≈ 50× (`controller.js` `#arrived` → `#have` → `want()` and `#fillSize` → `#parts` → `wantOrder`, two to three a
  frame landed). Refuted below 5×. A fix row if its share of the view worker's busy samples is ≥ 5 %.
* R9: a pass a frame landed, each over the whole decode order (`serveKept`'s filter): O(N·W) callbacks. A fix row only
  if ≥ 5 % of the downloader's busy samples.
* R10: the stall watch re-armed at every arrival (`watch`), ≈ 1.1 a frame against ~one a run: needed only to keep the
  deadline sliding; below the bar unless its samples say otherwise.
* R11: 0. Refuted by any timer firing while still.

## Results

**Harness change before the counted run (15:40 UTC).** A first counted start at about 15:38 UTC on `c17bfbb2e` was stopped
inside its first visit, no row kept, because its CPU samples were self-only; a second uncounted smoke then checked
the change. The counted run is on `94178ce35`: the same probe, coverage and session, the samples also inclusive and
each target named by its CDP session. Nothing above changed.

**Run.** 2026-12-22 15:41–15:45 UTC, `94178ce35`, 5 rounds × (cold, reopen), every visit shown and filled. Rows:
`lab/waste-client/rows/2026-12-22.jsonl` on `claude/waste-client` (`8a5abc31b`); the table below is
`python3 lab/waste-client/table.py` on them, median (range) of 5. *Measured* are counts; *theory* is the floor column.
CPU is in 200 µs samples of the thread's busy time (idle and the probe's own frames out), a share on this container.

**The session's shape moved with timing.** On the loopback the window (512 frames) filled in about a second, so in
rounds 1–4 the 30 steps ended after the fill and the jump asked 88 misses; only in round 0 did the jump land inside the
fill (89 frames held), asking 511. The counts below are the same in both shapes but where said.

| # | resource | floor (theory) | cold, counted | reopen, counted | ratio | verdict |
| --- | --- | --- | --- | --- | --- | --- |
| R1 | frames on the wire | 600 / 0 | 600 (600–631) | 0 | 1.0 (1.05 in round 0) | needed: the 31 are the ended run's frames in flight when the jump's ask ended it, sent again (`downloader.js` `serveWant`, *a head the ended run had in flight crosses twice*; `re-asking-the-fill-after-an-ask.md`) |
| R2 | MB received | 158.2 / 0 | 158.2 (158.2–166.3) | 0.0 | 1.0 (1.05) | as R1 |
| R3 | decodes ÷ `FrameStore.put` | 600 ÷ 600 | 600 ÷ 600 | 600 ÷ 600 | 1.0 | nothing |
| R4 | wants sent / indices | 2 / the misses | 1 / 88 (88–511) | 1 / 88 | ≤ 1 | nothing: the store's dedup held the whole scroll to no want |
| R5 | messages a frame | 4 | 5.0 | 4.0 | 1.25 cold | needed-ish: the fifth is `cached` (`downloader.js` `toCache`), the telemetry's counts and `?strip=1`'s kept cells; a few hundred bytes a frame, below the bar |
| R6 | JS copies of each coded byte, downloader | 1 | 3.0: `take` 0.99, `dispatch` 1.0, `store` 1.0 | 0 | 3.0 | `take`: the default reader's assembly, the open owner decision on BYOB (`docs/CLIENTS.md` §Reading a frame whole); `dispatch`: needed (the bytes are transferred to a decoder); **`cache.js` `store`: waste**, one whole copy (158 MB a cold visit) to put the 8-byte digest after the bytes in one buffer |
| R7 | hash passes over coded bytes | 1 / 1 | 0.99 | 0.99 | 1.0 | needed (decided 2026-10-11); `cache.js` `digest` is 654 of the downloader's 2 852 busy samples cold, 378 of 1 075 reopen |
| R8 | `wantOrder` calls | 33 | 1 792 (1 786–1 884) | 1 794 | **54** | **waste**: `controller.js` `#arrived` runs `#have` (→ `want()` → `#parts` → `wantOrder`) and `#fillSize` twice (→ `#parts` → `wantOrder`) for every frame landed, each a sort of all 600 frames; the order moves only when the reader does. **2 091 (1 850–2 221) of the view worker's 3 655 busy samples, 57 %** cold, 2 022 of 3 517 reopen |
| R9 | `serveKept` passes / `owed` callbacks | 602 / O(frames) | 1 803 / 810 776 | 1 798 / 808 216 | 3.0 / ≈ 450 a pass | **waste**: `downloader.js` `serveKept` runs from every `pump` and `serveWant` and filters the whole decode order each time, cold too when the cache holds none of it; **740 (411–851) of 2 852 busy samples, 26 %** cold, 412 of 1 075 (38 %) reopen |
| R10 | timers set, downloader | ~1 a dispatch + 1 a run | deadline 600, stall watch 688 (688–1 143) | 600, 0 | 1.1 a frame for the watch | needed to slide the stall deadline; `watch` 75 busy samples cold (3 %): below the bar |
| R11 | wake-ups while still (5 s) | 0 | 1 stall watch + 5 telemetry polls | 5 telemetry polls | — | the polls are `?telemetry=1`'s panel, once a second by design (`viewer.js` `poll`; off by default). **The one stall-watch firing refutes the prediction of 0**: `watch`'s timer, armed while the last frames were owed, fires once about 3 s after the last byte, finds nothing owed and arms nothing. By the bar as written a wake-up while still is material; it is one callback a fill, and the stall's arming is being rewritten already (the queue's row on the stall's start, appended 2026-12-22), so no row of its own here |
| R12 | memory held after the stop | 256 MiB | 264 (view worker 257.0, downloader 2.8) | 264 | 1.03 | nothing |
| R13 | OPFS writes / reads | 600 / 600 | 600 written (the reopen lists 600 kept) | 600 reads | 1.0 | nothing. The probe's OPFS-handle wrappers counted nothing (its defect, not the product's); writes are counted by the reopen's listing, reads by `Blob.arrayBuffer` |

Seen here, owned by another area: the paint rebuilds and uploads the 65 536-entry window table on every paint
(`paint-worker.js` `windowPass`, 716 of the view worker's busy samples), the DECODE area's page row P6.

**Predictions against the result.** R1–R4, R12, R13 as predicted. R5, R6 (4 copies counted as 3 in JS plus the hash's
copy into WASM, as predicted), R8 (54×, predicted ≈ 50×) and R9 as predicted, and R8 and R9 are past the 5 % bar.
R10 as predicted. R11 refuted: one wake-up, not zero.

## Actions

Three fix rows, each with its review, appended to `docs/queue-measure-2026-12-22.md` (each needs this row's review):

1. **The want order once a want** (R8): `controller.js` computes the order and its decoded part when the want changes,
   and `#arrived` reads them; expected `wantOrder` calls ≈ 33 and the view worker's busy samples about halved.
2. **The kept pass on need** (R9): `serveKept` does no pass over the decode order when nothing of it is kept and not in
   hand; expected `owed` callbacks O(frames) and a quarter to a third of the downloader's busy samples gone.
3. **The cache's write without the copy** (R6): `cache.js` `store` writes the bytes, then the 8-byte digest, through
   the one writable; expected copies 2 (`take`, `dispatch`), 158 MB less garbage a cold visit, the file format unchanged.

Not acted on, with why: R5's `cached` message (below the bar); R6's `take` copy (an open owner decision);
R7 (decided); R10's watch (3 %); R11's one firing (above).

## For the owner, in plain words

One reading session on a 600-slice CT-like series (a cold open, 30 steps, a jump to the end, the fill, five seconds
still, then the same again with the cache warm) was counted function by function from outside the product. The
bytes, frames, decodes, memory and disk files are what the session needs and no more (each within 5 %). Two places
burn CPU for nothing: the view worker re-sorts the whole series' order two or three times for every frame that
arrives, though the order only changes when the reader moves (about 1 800 sorts where 33 do; more than half of that
thread's work during a fill, the thread that also paints), and the downloader re-scans its whole want for kept frames
on every event (a quarter to a third of its work). And the cache copies every frame once more than it needs to, to
append an 8-byte checksum. Each has a fix row with a review; each must show by an interleaved run that it slows
nothing. These are counts on a cloud container over the loopback: on a phone the same work costs more time, but no
phone time is claimed here.
