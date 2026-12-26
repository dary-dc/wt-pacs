# FRAME-BUFFER-REUSE-THEORY-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/frame-buffer-reuse` at `20734025a`, draft PR 987 into
`claude/release-v0`: `docs/client/evidence/frame-memory-ownership.md` §Reusing a let-go frame's buffer, its lines in
`docs/client/design.md`, `design.html` and `docs/lines/client.md`. Docs only; nothing built or run, here or there.
2026-12-26.

## What was rechecked

* **Sources, read again 2026-12-26** at the tags the page names: `gin/array_buffer.cc` `kZeroFill | kReturnNull`
  (lines 39-41); `bucket_lookup.h:171-172` "The largest bucketed order is 20, storing nearly 1 MiB (983040 bytes
  precisely)"; `partition_bucket.cc:1306-1312` `PartitionDirectMap(...)` then "Memory from PageAllocator is always
  zeroed." and `*is_already_zeroed = true;`; `partition_root.h:2239-2240` `} else if (!is_already_zeroed) { memset(object,
  0, usable_size);`; `partition_page.cc:204-207` `PartitionDirectUnmap(this);`; WebKit `ArrayBuffer.cpp:205-206`
  `Gigacage::tryZeroedMalloc(Gigacage::Primitive, allocationSize)`. Every quote holds, verbatim.
* **Client lines** at the branch: `frame-buffer.js` (`new ArrayBuffer(bytes)`), `htj2k.js:71`, `av1-frame.js:34`,
  `store.js:64` (the eviction loop), `controller.js:81,164`, `decoder.js:65-67`, `paint-worker.js:243-262` (the upload
  at :261 before any `await`), `cache.js` (coded frames only). All as the page says.
* **Numbers, recomputed (derived):** the fixture table (4.08, 4.91, 17.04, 0.26 MB a frame; 65, 54, 15 frames in
  256 MiB); 1.385 = 1 + (1.205 + 0.275 + 0.478 + 0.145 + 1.957) / 10.553 and 1.271 without the 1.205, from PR 931's
  second-clause table; every gesture cell (20-28 -> 22-30 and 70-99 -> 76-107 slices/s; 108-151 -> 99-139 and 31-43 ->
  28-39 ms; 0.47-0.65 s; 167 and 56 ms a `dbts_b1` frame; 38-53 ms off a reopened `dbts_a1`); the 12.4 ms of 151; the
  crossing band 22.9-25 of 19.9-27.8 (26 %). All recompute.
* **Docs:** design.md moves the ring to *closed* in its Decided row and its prose; design.html holds no claim the page
  does not; the line doc trimmed under its size (as the row's gate log says).

## Advocate for reuse

* **B1, blocker: the first pass past the window is decode-paced on fast links, and the page says it never is.** The
  table's row "scroll past the window, first pass" and the verdict ("every first pass ... untouched") rest on the
  cellular world p50 and p90 alone (103 and 309 Mbit/s). `link-conditions.md`, the source the brief names, also gives
  a phone on Wi-Fi 40 · 218 · 468 Mbit/s (world), 135 · 387 · 618 (US), and US cellular p90 625. `dbts_b1`'s 2.15 MB
  coded frame is then 37 ms at 468, 44 ms at 387, 28 ms at 618 and 625 (*derived*), against the page's own 36-50 ms of
  decode a frame at three decoders: at a fast Wi-Fi (world p90, US median and up) the first pass is paced by the decode,
  the same regime as the row the page calls the only case. A first pass is a more common gesture than a re-scroll over
  frames already held on disk, so the page understates the gesture in which reuse could be seen. Fix: correct the row
  and the verdict's sentence in place (the page's §2 and §Verdict), with the links at which each holds; restate
  whether the brief's rule still closes it (the crossing argument may well still hold: the band and the 9 % are the
  same) and whether the reopening cell changes. Theory only; nothing to run.
* m1. WebCodecs' read also takes a fresh `new ArrayBuffer(size)` (`av1-webcodecs.js:169`) for `copyTo`, which accepts
  any buffer of the size; the page's "HTJ2K and dav1d only: WebCodecs' read takes no `frameBuffer`" is true of the
  name but leaves out a fresh buffer of the same kind on the view route a phone takes first.
* m2. A frame is also let go when its exact frame replaces it (`store.hold`'s `set`) and by `store.drop`, not only at
  eviction; the hand-back as written covers eviction only. Size differs (8-bit view, 16-bit exact), so few would match.
* m3. Battery and the collector's backlog of let-go 17 MB buffers (memory a phone may kill a tab for) are named and
  left to C9; fair, but they are the advocate's strongest case and the page's plain-prose paragraph does not mention them.

## Advocate for leaving it as it is

* m4. The 1.205 ms is `copy-out` against `copy-kept`, whose kept buffer is the same one every frame and warm in the
  cache; a handed-back buffer is a frame 15 or more frames old, cold. At `dbts_a1`'s 4 MB the arm's difference is then
  an upper bound on what a hand-back saves (*theory*); at 17 MB both miss the cache. The page should say so.
* m5. In the case it keeps (frames already on the device), the cache's copy (row 6, 0.478 ms) is not on the wait, so
  the factors are 1.340 and 1.226 (*derived*): 20.5-28.7 -> 22.4-31.4 slices/s, the same 9 %. Nothing changes but the
  labelled inputs.
* m6. The page traces Chromium only, and the iPhone may be the most common reader's platform (this queue's rule,
  *not confirmed*); WebKit's large-allocation path is "not traced". The reopening cell says "the phone's Chrome": it
  should name the engine (Chromium on Android), since an iPhone's Chrome is WebKit.
* m7. The hand-back's paint deferred before the GL context (`view-worker.js:50`, `gl.promise.then(draw)`) is a third
  state besides "on screen" and "painted": a frame queued for its first paint must not be handed back. Only at start,
  and the current frame is never the farthest; one line in §3.

## Verdict

Not ready to merge: B1. FRAME-BUFFER-REUSE-THEORY-FIX and its review appended to `docs/queue-measure-2026-12-22.md`.
m1-m7 for that fix where they touch the same sections (m1, m4, m5, m6, m7 are a sentence each), else for the gathering
row. The ring's closing by the owner's rule (a constant) is not in question.
