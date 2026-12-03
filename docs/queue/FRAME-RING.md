state: done
started: 2026-12-03 15:13 UTC
heartbeat: 2026-12-03 16:28 UTC
by: fRiY5GC6
outputs: claude/frame-ring dcd217509 (from claude/memory-churn 0299a59c7): the port 81c6ac6d8 behind pixels: "slots"; docs/client/evidence/frame-slots.md (the page, §3 races and mutants, §4 pre-registered, §5 results); lab/viewer/frame-slots.mjs, frame-slots-summary.py, rows/frame-slots.jsonl; pointers in docs/client/design.md, frame-memory-ownership.md, docs/lines/client.md. No PR (none asked), not merged, no default moved.
## Resume
Done. scripts/gate.sh --quick on dcd217509: GATE OK in 612 s (skips: --quick's rebuild and absence checks, native painter and window, stacks end to end, cross-codec and Firefox, nginx). Next: FRAME-RING-REVIEW.
## Result
**Built; does not hold against transferred frames on this host** (frame-slots.md §5, *measured*, 6 interleaved rounds x 3 cells x 4 arms, 72 loads, no error).
Named "slots" in code (the glossary's word; "ring" is io_uring's and the wire buffers'). The page carves one SharedArrayBuffer (store budget + 6
in flight), a decoder claims a slot by compareExchange as its decode begins, only the view worker frees, a dry decoder posts "dry" and waits
for "freed". 11 races each with a test; 14 mutants, each caught. Not tested in node: the paint's take check and the wait for the paint module (no GPU).
dbts_b1-q8-g1, 30 s cine: peak 5 391 MiB shared (release), 798 transferred (memory-churn), 844 slots, 858 slots' (A/A, not VOID).
The slots' cine still rose 206-311 MiB over the fill's end (bar 64): the same growth as transferred frames (173-278), so not frame memory
(cause not established). At rest +96 MiB (the six spare slots: 546 vs 450). Fill slots/transfer 1.11 [0.96-1.32] (bar 1.10), slots/release 0.98.
dbts_a1 held whole: all arms within 16 MiB, fill a tie. Scroll cell uninformative (every step's frame already held, all arms); first picture
not on the status line for unchecked view frames; exactness not checkable (views carry no digests). Host 0.44-0.92 busy, 10 decodes/s.
Fixtures and limits: dbts_b1 (50 x 2560x3328, 10-bit, Q8 G1 view, window 15) and dbts_a1 (56 x 1142x1785, cut view Q8 G1), one 4-core
15 GiB container, headless Chromium, SwiftShader, software decode, loopback, PSS; no Firefox, WebKit or phone.
**In plain words.** Every decoded slice needs memory. The release takes a fresh block per slice that Chrome does not count, so a cine piles
up gigabytes; the memory-churn fix hands each block over in a way Chrome counts, so it cleans up as it goes. The slots carve all the memory
once and reuse it, a fixed ceiling whatever Chrome does. Built into the viewer they work, but here they buy nothing over the hand-over: the
cine peaks at 844 MB against 798, because the rest of the growth is other garbage the slots do not touch; they keep about 96 MB more at
rest and opened the largest volume about 11 % slower. Recommendation: keep transferred frames as the fix; leave the slots unmerged on
their branch; revisit only if a phone shows its collector reaching transferred frames too late. Owner decisions: none needed now.
