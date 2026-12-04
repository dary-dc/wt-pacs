state: started
started: 2026-12-04 16:26 UTC
heartbeat: 2026-12-04 16:31 UTC
by: GnV9upHZ
outputs: claude/lossless-back, from claude/release-2026-12-04 (c299b0c32)
## Resume
Found (measured, headless Chromium here): Chromium's own WebTransport throttle. Sequential refused dials 1 s apart: rejection after 18, 14, 31, 61, 92, 129, 180, 610, 674, 3386, 4883 ms, then every dial still pending at the 5 s dial deadline (dialMs) and closed there, so no handshake ever reaches the network again: the probe's 11 errors, then silence. The downloader itself recovers in node with a fake transport (client/transport/back.exp.mjs, uncommitted). Next: whether a dial recovers once a server is back (throttled with and without the deadline, after idle), then the fix and its test.
