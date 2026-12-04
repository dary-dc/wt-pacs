state: started
started: 2026-12-04 04:26 UTC
heartbeat: 2026-12-04 04:32 UTC
by: mUP5JpbP
outputs: claude/hardware-table (from claude/release-2026-12-03, Amendment 16); a draft PR into main
## Resume
Sources read and checked (nothing pushed on the output branch yet): WebKit 5dbb0d4 LibWebRTCCodecs.cpp:104-143 (AV1 WebCodecs on with hardware); Chromium 157.0.8103.79 video_toolbox_decompression_session_manager.mm:249-251, io_surface.cc:221-233, format_utils.cc:40-41 (Mac 10-bit -> P010 -> null), video_frame.cc:117-118 (ABGR is WebCodecs RGBA); bugzilla 2071132 (fixed 160), 1969762 (open). Phone rows: claude/phone-run-2 docs/phone-rows/raw/2026-11-22/probe/rows/rows-2026-11-22.jsonl; per-load logcats of the round name no c2.qti.av1 (only the probe's and the dry run's first).
Pushed on claude/hardware-table: 8f1f82312 rows; the table and section 19; corrections in hardware.md, hardware-10bit.md, webcodecs-profiles.md, browser.md, decode/README.md, navigation-memory.md (299e29b08). Next: engines.md check, comment budget and gate --quick, line doc, draft PR into main, done.
