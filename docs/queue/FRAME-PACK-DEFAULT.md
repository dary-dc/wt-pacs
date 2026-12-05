state: done
started: 2026-12-05 17:26 UTC
heartbeat: 2026-12-05 18:49 UTC
by: 31hkoosG
outputs: claude/frame-copy aab3de931 (code 15e8b0819, from f4aee33b5), no PR, not merged (the brief); rows lab/viewer/rows/frame-pack-default-{time,dav1d,memory}.jsonl and their vmstat; evidence docs/client/evidence/copying-a-frame-out-of-the-decoder.md §3.5; gate log and mutants in docs/queue/FRAME-PACK-DEFAULT/
## Result
**Adopted: the native pack (D) is the default, no regression in time, memory or exactness, on both decoder routes.**
* Code (`15e8b0819`): `av1.js` init packs natively unless `{"pack":"loop"}` (today's A, kept for a measurement). Review m1 closed: the test now counts the native copies through the heap's `subarray` (one a row where taken, none for signed, split or offset frames), drives the default through `init`, and has an unsigned frame with an offset. 8 mutants (`mutants.txt`): 7 killed; the module's initial value is equivalent (init always sets it). A test proxy that broke native copies was fixed to bind methods.
* Review m2 closed by measurement (pass W, dav1d route under `refuseWebCodecs`); n1 and n2 corrected in place in §3.3 and §3.4.
* *Measured* (§3.5, pre-registered `df0dbcf1e` before its run; A/A resolves in every cell, the clip included): D ÷ A decode 0.555 `dbts_b1` (251 → 138 ms), 0.477 `dbts_a1` cut, 0.564 `usb_cine`, 0.521 on dav1d (272 → 141 ms); fill 0.50–0.77. PSS peak in a 90 s cine within 64 MiB of A's everywhere (+31, −106, −3 MiB medians; worst round +45); malloc and post-collection PSS A's. Digests of 15, 56 and 64 held frames the same in every arm.
* Fixtures and limits: one 4-core cloud host, headless Chromium 158, software decode, loopback; `dbts_b1`, `dbts_a1`'s cut, `usb_cine` (not breast); 8 rounds time, 3 memory; no phone, Firefox, WebKit or colour. Host at ≥ 95 % busy 30 of 352 s (T), 10 of 116 (W), 333 of 3098 (M); D lower than A in every round.
* Gate: `scripts/gate.sh --quick` green on `aab3de931` (56 steps, skips as listed in the log; needed fetch_openjph.sh, fetch_xxh3.sh and ingest's pip requirements here).
* Docs: client design.md's decision moved to *Decided* (2026-12-05, *the rule*), the phone's cell left *Open*; client README; docs/lines/client.md.
* The phone's command (§4) is ready with the new arms; FRAME-PACK-DEFAULT-REVIEW is next.

**For the owner, in plain words.** After the browser decodes a slice, the page copies its grey picture into the frame it keeps. That copy used to go one pixel at a time in JavaScript; now it goes one row at a time with the browser's built-in copy, then one quick pass finds the darkest and brightest values. This is now on for everyone, on both of the page's decoders. I first ran the old way against itself to check the measurements are steady (they are, within 4 %), then the old against the new, mixed in turn: a DBT slice takes about half the time to come out of the decoder (251 to 138 ms on `dbts_b1`), the series fills in 0.8 s instead of 1.4 s, the memory in a 90-second cine is the same, and every checked frame is bit-for-bit identical. The old way stays reachable with one setting so a phone can be measured both ways with one command. These numbers are from one cloud machine, not a phone.
## Resume
Done 2026-12-05 18:49 UTC. Nothing owed by this row; its review is FRAME-PACK-DEFAULT-REVIEW.
