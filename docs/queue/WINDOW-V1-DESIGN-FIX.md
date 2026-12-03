state: done
started: 2026-12-03 06:06 UTC
heartbeat: 2026-12-03 06:09 UTC
by: AxxeckVX
outputs: claude/window-v1 4356f3f82 (ask-model.md §13 fixed, §13.11 Fixed; docs/lines/client.md)

## Resume

Done. Nothing left. WINDOW-V1-DESIGN-FIX-REVIEW reads §13.10 against §13.11 and the fixed §13.

## Result

* **B1 closed** (theory). §3.4 and §4 stand: S1 is quoted verbatim there, "The Image Display shall not skip slices during
  manual or automatic scrolling", and nothing found since contradicts it. Rule 4 no longer drops slices on a DBT scroll;
  O1 gains (d), S1's own note, "the display will show all slices rather than scrolling faster": input taken at the paint
  rate. (a)-(c) are said not to meet S1 for DBT. Recommended: (d) for a DBT scroll (new step 3b), (a) for a jump and clips.
  Cost of (d): a gesture covers ~21 slices a second on the phone from the cache (D, its decode rate) and, on a first pass,
  only what the link brings (the phone painted 6 where the hand asked 25, M).
* **B2 closed.** Step 5 predicted against today's centred default (a re-split, ~7 -> 5 behind, R2 a tie) and against
  v0 (a tail added). J: a tie within tolerance (COMMIT §6). B: its tolerance written as G*T bytes over today's.
* Other items, each one line in §13.11: rule 7 folded into O3 (six rules); §13.2's sentence names cells taken from
  today's behaviour; rank 0 on its own session (ranks 1 > 2 > 3; O3's cost up to ~2x); O4's cost, PR 473's account
  named a fit; O5 written as a question; the WebSocket line; idea 10 closed (series-root.sh writes `$WT_URL/id/<hex>`,
  cacheOf keys by it: read, not run); the tail argued by latency (133-135 ms); step 4's two denominators (x0.67 P, x0.45 V).
* Fixtures and limits: none opened; §13.8's (dbts_b1, dbts_c1 rows on one cloud container; one phone on home Wi-Fi,
  12 pairs a cell). Code read at claude/eval-release dee246400. Gate not run: docs only, no merge.
* For SCROLL-BACKLOG-REVIEW (not this row's to change): B1's question reaches its queue half; under (d) it acts on jumps.

*For the owner:* the window proposal had two problems, both in reasoning, and both are fixed in the text. First, it
let the viewer skip slices you scroll past faster than they can be shown, while the breast-imaging display standard,
quoted earlier in the same document, says no slice may be skipped for tomosynthesis. The standard's own answer is
now an option and the recommendation: when the phone cannot keep up, the scroll goes only as fast as the display
(about 21 slices a second on our phone), so every slice is seen and the label never names a slice not on screen; the
price is that a fast flick covers less distance. A jump, and ultrasound clips, are not bound by that rule and keep
the simpler "show where you land". Second, three predictions compared against the wrong "today": the current window
already keeps slices behind you, a far jump after the window has filled is a tie rather than faster, and the bytes
guard now has a written tolerance, so the proposal cannot fail its own test by design. The question for you is O1:
(d) for scrolling tomosynthesis, as recommended, or one of the skipping options.
