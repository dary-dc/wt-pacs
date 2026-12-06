state: done
started: 2026-12-06 23:50 UTC
heartbeat: 2026-12-06 23:51 UTC
by: jwkCNjDy
outputs: claude/cache-cold-read a10945a3b (commits a4d191f6a, 2bc489ce3, a10945a3b on f8ae09797): docs/client/evidence/cache-options.md §8; docs/client/design.md's open line on the cache; docs/lines/client.md. Nothing built, nothing run, no PR, not merged.
## Resume
Done 2026-12-06 23:51 UTC. Nothing to resume. Next: DECODED-CACHE-WORTH-REVIEW (a session that is not jwkCNjDy): `git diff f8ae09797 a10945a3b` on claude/cache-cold-read.
Checks: scripts/check_links.py 0 unresolved, scripts/comment_budget.sh ok; docs only, so no gate run.

## Result

1. **Verdict (theory, provisional until its cells run): a store of decoded frames is not worth a build now.**
2. **What changed since §7**: under the window the fill decodes 16 frames the window holds anyway, so the decoded writes need the
   reader's pace, not the decoders' (~7.5 new slices a second at the measured 127 MB/s, derived); the phone's write rate is no longer the reason.
3. **What it would save** (derived, the phone at its class's read floor 250 MB/s + a 22 ms floor taken from the cloud): ~44 ms a step
   back at G = 1 or a keyframe, and a reopen's first picture; ~0.45-1 s a step into the middle of a group of 8. A reopened window refills
   slower from it (~1.1 s) than from three decoders (~0.76 s). The coded cache already removes nearly all of a fast scroll's wait (cloud, REVISIT-COST).
4. **Its large saving is the group length's**: a bigger window (1 GiB on an 8 GB phone holds `dbts_b1` whole), G = 1, or the reader's slice
   first in a refill remove it with no flash written. Energy: hardware decode is the sourced order-of-magnitude lever; the read's sign
   against a software decode on a phone is not known. Wear: ~150 full series a day before a 2015 phone's sustainable rate (derived).
5. **Variants**: writing after the fill needs re-decodes (the window let the rest go); writing only frames behind the reader is the store's
   natural form under the window; a per-device switch buys little.
6. **Pre-registered (§8.6)**: arms C, C' (A/A), D (decoded, written while held), M (budget 1 GiB); five movements on `dbts_b1` G 1 and G 8;
   12 rounds; cloud first (checks only), then the phone (local). D gets a product row only if on the phone a step still waits >100 ms
   beyond the A/A under both C and M, D brings it under 100 ms, fill and reopen tie, and no frame is let go unwritten at a reading pace;
   if M alone does it, the window's budget is the row instead.
7. Fixtures and limits: no new measurement; numbers quoted from cell S (one phone), CACHE-COLD-READ and REVISIT-COST (4-vCPU cloud hosts,
   headless Chromium, `dbts_b1` only). Reading-pattern sources count no reversals; energy sources are a desktop, a board, a tablet's eMMC.
8. No owner decision asked.

**For the owner, in plain words.** You asked whether keeping the big decoded pictures on the phone could spare decoding and make going back
faster. The first time you see a slice it must be decoded anyway, so a store only helps when you come back to a slice the viewer has already
dropped from memory, or reopen a series later. Since the viewer now holds a window of about 15 slices instead of the whole series, the phone's
slow storage writes are no longer the problem: it only has to keep up with how fast you move, and it does at a reading pace. But the saving is
small in most cases, about 40 ms a step, and the only big one, up to a second, happens when you step back into the middle of a group of eight
compressed slices, which must be decoded from the group's start. That cost belongs to the grouping, and three cheaper fixes remove it without
writing anything to storage: a larger memory window on phones with 8 GB (the whole test volume fits), single-frame groups, or decoding your
slice before its neighbours. Reading back a whole window of decoded slices would even be slower than three decoders working at once. So I
recommend not building it now. The test that would change my mind is written: on your phone, if a step back still waits more than a tenth of a
second after the cheaper fixes, and the decoded store removes it.
