state: done
started: 2026-12-03 16:32 UTC
heartbeat: 2026-12-03 16:43 UTC
by: sNcoDwS4
outputs: findings below (blind review of claude/frame-ring dcd217509 against claude/memory-churn 0299a59c7); two blockers;
FRAME-RING-FIX and -FIX-REVIEW appended; nothing merged, nothing pushed to claude/frame-ring
## Resume
Done. Next: FRAME-RING-FIX (B1, B2, m1, m3), then its review. The node reproduction of B1: build a FrameStore (budget 15) and a
SlotLender over carve(21, 64), claim L slots and never free them, put every other claimable slot but one, post `dry`, put the last:
answered for L = 0 to 5, not for L = 6 and 7.
## Result
**Two blockers, both in what the page promises; no slot painted after reuse and none freed twice was found.** Blind review of
`claude/frame-ring` `dcd217509` against its parent `claude/memory-churn` `0299a59c7` (the diff, then the page). Nothing merged, nothing
pushed to `claude/frame-ring`. The row's own recommendation (keep transferred frames, leave the slots unmerged) stands; these
blockers matter only if the slots are taken up again, and for the page as evidence.

**B1. From the sixth lost slot the view stalls; it does not "shed a window frame".** frame-slots.md §1 (1): "the six spare slots
absorb that many, then each further claim sheds a window frame. Memory never grows; the window shrinks." The code sheds only at the
store's budget (store.js `shed()`: `if (this.#frames.size >= this.#budget)`), and a slot lost with its decoder can never be in the
store. With L slots lost, the store can hold at most budget + 6 − L frames: from L = 7 it never reaches its budget, so a `dry`
decoder is never answered; at L = 6 it is not answered if it was heard while a frame was still on its way, since a put at exactly
the budget trims nothing and frees nothing (*measured* in node on the branch's own `carve`/`claim`/`SlotLender`/`FrameStore`, budget 15:
"dry answered" for L = 0 to 5, "NO: stall" for L = 6 and 7). What follows (*derived* from downloader.js): the dry decoder owes a
frame and answers nothing, so the 10 s deadline replaces it and asks the frame again; every decoder then goes dry the same way and
each frame fails by name after `ATTEMPTS` = 2, so the view stops filling. Slots are lost by `replace()`: a crash, a decode over 10 s,
an unreadable delivery; losses add up until the series closes. Fix: answer a dry decoder by shedding whenever the store holds a frame
and no slot is free (the window shrinks, as the page says), with a test that fails today (seven slots lost, a dry decoder answered);
or say on the page that it stalls.

**B2. "No frame memory is ever allocated again, so memory cannot grow however long a cine runs" (§1) is not what the code does.**
The slots bound the frames the view worker holds. The decoders still allocate per frame: on the WebCodecs route av1-webcodecs.js
`readFrame` makes `new ArrayBuffer(frame.allocationSize())` for each picture (4:2:0 10-bit: about 1.5 × the frame's bytes, *derived*)
and copies it into the slot; `grey`/`planar` allocate two more. These are collector-counted, so they do not pile up as the release's
shared buffers did, but they are a collector's slack, not a ceiling by construction. They are a candidate (*theory*, not measured:
the rows record no route) for §5's 206–311 MiB rise over the fill's end "same growth as transferred frames ... cause not
established". Fix: §1 and §6 say what the ceiling covers (frames held by the view) and what it does not (each decode's staging
buffers, the exact frame below, a frame larger than its slot), and name this candidate as such.

**Minor.**
* m1. The carve is not capped by the series' length: `slotsFor` carves budget + 6 frames even for a series shorter than the budget
  (`dbts_a1`: 65 + 6 slots for 56 frames, *derived* from its 1142 × 1785 at two bytes; a small ultrasound clip: 256 MiB + 6 frames whatever its length). §5 measured no cost on
  Linux, where untouched pages are not committed (all arms within 16 MiB). On a phone the one large `SharedArrayBuffer` may fail to
  allocate, and `new SharedArrayBuffer` in `carve` is not caught, so the view would fail to start, not fall back. min(budget, frame
  count) + 6 costs one `Math.min`.
* m2. An exact press is outside the ceiling: the exact series runs on its own downloader (`connectExact`), whose config gets no
  `slots`, so its frame is a transferred buffer held in the controller's `#exact`. Correct and bounded (one frame, plus the one asked),
  but the brief's "the memory bound ... at every moment of ... an exact press" is the ceiling plus that frame; the page does not say so.
* m3. decoder.js `slotFor`'s comment "so a decoder holds one at a time" contradicts `IN_FLIGHT`'s "3 decoders × 2" and the AV1 path's
  `out()`, which starts the next decode (and its claim) while the last still holds its slot: a decoder can hold two.
* m4. Frames between a decoder's post and the store are not bounded by six: a decoder posts `done` as it posts the frame, so a busy
  view worker lets frames queue on the port; the decoders then go dry and the view sheds its farthest frame, a wanted one when nothing
  else is held (`#farthest` falls back to `last(held)`): a frame decoded twice (*theory*; the scroll cell cannot show it, every frame
  was already held).
* m5. The paint's take check and the wait for the paint module have no test (the page says so: no GPU in node). The browser check
  below runs the paint under slots but cannot make the check fire.

**What holds (each read in the code).**
* Painted after reuse: no path. Only the view worker frees, only a frame the store does not hold or never took (store `drop`/`put`,
  a stale generation in consumer.js, a refused cut frame, a late level picture, a decoder's failed or outgrown frame). The paint takes
  its frame from the store and uploads with no `await` between (controller `repaint`: `#shownFrame` then `paint`; paint-worker.js
  `paint`: `texSubImage2D` before its first `await`; the controller waits for the paint module before it picks). A frame painted again
  is drawn from its texture. `valueAt` looks the frame up after its imports; the ledger slices before it awaits.
* Freed twice: no path. Each let-go path ends the frame's way (a stale frame returns before the store; a turned-away frame is never
  put; a second put frees the new frame, not the held one; an outgrown frame is posted without its slot). `free` throws on a take
  that is not the slot's.
* Lost: yes, only with a replaced decoder (its claimed slot, or a delivery the page could not read), as §1 says; its effect is B1.
* Tests and mutants: the four node suites pass on `dcd217509` (frame-buffer, decoder, controller 63/63, consumer). Three mutants of my
  own, each caught: the store's trim without its free; the shed only over the budget; an outgrown slot kept, not handed back.
* §5's numbers: `python3 lab/viewer/frame-slots-summary.py lab/viewer/rows/frame-slots.jsonl` gives the result's medians as written
  (cine-past peak 844 slots, 798 transfer, 5 391 release MiB; fill slots/transfer 1.11 [0.96–1.32]; at rest 546 against 450).
* Not done here: the gate (its prerequisites were missing in this container: the WASM client's pkg, the decoder vendor; the row's
  `gate.sh --quick` on `dcd217509` was green, 612 s). The viewer check (`client/viewer/check.mjs`, fixture `us_cine_smoke`, 3 HTJ2K
  frames) failed identically with and without `pixels: "slots"` (0 of 3 frames received, both arms: this container or this fixture, not the
  change), so it says nothing about the slots; the row's 72 browser loads under slots without an error stand as the browser evidence.

Fixtures and limits: a reading of the code at `dcd217509`; the node reproduction uses the branch's own modules with a 15-frame budget
and 64-byte slots, no browser, no decoder; §5's rows re-summarised, not re-run (`dbts_b1`, `dbts_a1`, one 4-core container, headless
Chromium, SwiftShader); no phone, no Firefox, no WebKit.

**In plain words.** The slots are a fixed set of memory boxes for decoded pictures. I looked for three ways they could go wrong: a box
painted after it was reused (none found), a box handed back twice (none found), and a box lost for good (yes, when a decoder is killed
while holding one). The page says losing boxes only makes the window smaller; in fact, once about six are lost, the boxes left all sit in
the store, which hands one back only when it is full, so a decoder waiting for a box can wait forever and the view stops filling (shown
in a small test). The page also says no picture memory is ever made again; the decoders still make a temporary buffer per picture,
which the browser cleans up later, a likely part of the extra memory the row could not explain (not measured). Neither changes the row's
advice: keep transferred frames, leave the slots unmerged. FRAME-RING-FIX and FRAME-RING-FIX-REVIEW are appended, and block no merge.
Owner decisions: none.
