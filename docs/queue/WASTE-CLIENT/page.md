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

Not yet run. The rows will be at `lab/waste-client/rows/` on `claude/waste-client`, the table recomputed from them by
`lab/waste-client/table.py`.
