state: done
started: 2026-12-26 11:28 UTC
heartbeat: 2026-12-26 11:37 UTC
by: qhjB2SwV
outputs: claude/frame-buffer-reuse 20734025a, PR 987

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

Done: `docs/client/evidence/frame-memory-ownership.md` §Reusing a let-go frame's buffer on `claude/frame-buffer-reuse` 20734025a, draft PR 987 into `claude/release-v0`; design.md, design.html and the client line updated (line doc trimmed under 12 288). Theory only; nothing built or run.
(1) Read (Chromium 141.0.7390.0, WebKit-7626.1.17.10.8, mmap(2)): every buffer over 983 040 bytes is a fresh zeroed mapping in PartitionAlloc, unmapped on free; so the 11.4 % is mostly the kernel's faults and zeroing (split not measured). Reuse removes it only for a frame that replaces one let go; a kept frame needs fresh memory with or without reuse, and a carved ring only moves its faults.
(2) Per gesture on the four fixtures at 256 MiB (derived on the phone's predicted decode and the runner's ratio): opening fill, scroll in the window, first pass past it, jumps and the next series show nothing; one case could show it: `dbts_b1` scrolled past its 15-frame window over frames on the device, 20-28 -> 22-30 slices/s, crossing IHE's 25 in part of that band.
(3) Least code: the store hands an evicted frame's buffer back, transferred, to its decoder (one spare each, matched by size), ~15 lines; the transfer excludes (c)'s races; a shrinking budget gives memory back as today.
Verdict: no change proposed; the ring of frame slots closed (a constant, out by the owner's rule). What would reopen it: PR 931's copy-out/copy-kept arms at `dbts_b1`'s 17 MB frame in a phone's Chrome, with the phone protocol's cached decode; named, not queued (nothing in this queue runs on a phone).
Gate: --quick --no-browser stops at prerequisites (WASM client not built); docs steps by hand green (links: 3 unresolved, as on the base). CI did not run.
In plain words: each decoded picture takes brand-new memory, about an eighth of the decoding on the test machine. Reusing a thrown-away picture's memory saves that only when a picture is thrown away, which in most reading never happens, and while pictures arrive over the network the network sets the pace. Only a very large tomosynthesis series scrolled back and forth on a phone might go ~9 % faster, and that rests on predictions, so nothing changes.
Owner's decision: none.
