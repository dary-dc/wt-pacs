state: done
started: 2026-12-04 04:26 UTC
heartbeat: 2026-12-04 04:33 UTC
by: mUP5JpbP
outputs: claude/hardware-table b303a9351 (from claude/release-2026-12-03 1d02a7188, Amendment 16); draft PR 490 into main; docs only
## Result
1. docs/decode/hardware.md §On one screen: AV1's three profiles (bits, layouts, what chips take, what each carries here) and nine browser-platform rows (chip reached; 10-bit 4:0:0; from the chip; from software; M, S or not known).
2. The phone's probe on main's path: hardware.md §19 (result, why from the sources) and its rows stripped, docs/decode/hardware-probe/2026-11-22.json (from claude/phone-run-2 raw/2026-11-22/probe/rows).
3. Corrected in place, each at its source: Safari's WebCodecs AV1 is hardware where the device has it (WebKit 5dbb0d4 LibWebRTCCodecs.cpp:117-143); Android's frame is RGBA, Chromium's ABGR (157 video_frame.cc:117-118; measured); Android 8-bit neutral grey exact (measured); WebGL2 RGBA16F 1024 levels, none exact (measured; hardware-10bit.md §6 corrected); the S23 decodes AV1 in hardware, c2.qti.av1.decoder, 4:0:0 fails at flush (measured); navigation-memory.md's "the phone decoded the view in hardware" withdrawn (prefer-software at 3dbe295a3; no per-load logcat names the decoder); Firefox 160 CPU-plane frames I420P10/P12, texture frames still BGRX (bugzilla 2071132, 1969762); Chrome on a Mac at 10 bits asks 420YpCbCr10BiPlanar, which is P010, format null (157 session manager .mm:249-251, io_surface.cc:221-233, format_utils.cc:40-41). Also webcodecs-profiles.md, browser.md, decode/README.md.
4. Not known, said so: any desktop hardware decode, Safari's 4:0:0, Firefox 160's frame, a hardware frame at a view's size, the S23's chip part number.
5. Checks: comment_budget, check_links (0 unresolved), check_personal_paths pass; gate.sh --quick stops at its prerequisites here (the WASM transport is not built). No code changed.
Fixtures and limits: one phone (Galaxy S23, Android 16, Chrome 157), 256 x 256 lossless units, four decodes each, 2026-11-22; sources read 2026-12-04; nothing run today.

For the owner: the hardware-decode facts were spread over five pages, and some contradicted what the phone measured. Now one table at the top of hardware.md says, per browser, whether a page can reach the hardware AV1 decoder and what comes back. The short answer is unchanged: no browser hands back a 10-bit hardware frame's samples, so none can check the view, and software decode stays. What changed: on the S23 the hardware decoder exists and works for normal 4:2:0 video, but refuses our grey 4:0:0 view; its frames come back as 8-bit RGB, which is exact only for 8-bit grey; Safari uses hardware AV1 on its own on newer Apple devices; Chrome on a Mac decodes 10-bit in hardware but cannot give the frame back; an older note saying the phone decoded our view in hardware was wrong, since the product asks for software. PR 490, docs only, waits for review.
## Resume
Done. Draft PR 490 into main (its diff also shows PR 487 until that merges).
