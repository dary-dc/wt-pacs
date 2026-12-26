state: started
started: 2026-12-26 11:28 UTC
heartbeat: 2026-12-26 11:35 UTC
by: qhjB2SwV
outputs: claude/frame-buffer-reuse cae58b929

## Plan

Decided: whether reusing a let-go frame's buffer gives a gain a reader sees in a common gesture; theory, no product change.
1. What the fresh buffer's 12 % is: read the allocator (Chromium's PartitionAlloc as gin calls it, WebKit's ArrayBuffer), the kernel's
   anonymous mapping, the collector; say which a reused buffer removes and which it only moves.
2. When it can help: per gesture (opening fill, scroll inside and past the window, a jump, the next series) and per fixture
   (`dbts_a1`, `dbts_b1`, `dbts_c1`, `usb_cine`) against the 256 MiB window, the link's pace (link-conditions.md) and the phone's
   predicted decode (exact-decode-and-frame-memory-on-a-phone.md); 25 frames/s (scroll-rate-and-skipping.md) and 100 ms the lines.
3. The least code: the store hands an evicted frame's buffer back to its decoder, matched by size; races (paint, check, disk); a
   shrinking budget. Against (c) and doing nothing.
Checked by: every number labelled theory, derived or measured with its fixture; the brief's rule applied as written (no gain seen in a
common gesture: close the ring; else one phone cell named, nothing built).

## Resume

2026-12-26 11:35 UTC: 2026-12-26 12:20 UTC: section written on claude/frame-buffer-reuse cae58b929 (frame-memory-ownership.md §Reusing a let-go frame's buffer). Next: design.md and design.html lines, line doc, gate docs steps, draft PR into claude/release-v0, done.
2026-12-26 11:28 UTC: claimed. Next: the brief.

## Result
