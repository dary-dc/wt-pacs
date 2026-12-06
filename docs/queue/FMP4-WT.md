state: done
started: 2026-12-06 09:06 UTC
heartbeat: 2026-12-06 09:17 UTC
by: SdgMnZa7
outputs: claude/us-element bb5c22ce0 (protocol 07cd2cafb; probe lab/element/fmp4/; rows lab/element/fmp4/rows/fmp4-wt-2026-12-06/; evidence docs/video-containers/evidence/fmp4-wt.md); FMP4-WT-REVIEW appended
## Resume
Done. Nothing owed by this row; its review is FMP4-WT-REVIEW. The usb_cine_long function check was not run (zenodo HTTP 504 twice).
## Result
Fixtures: uscine_crc1 (21 frames, 552x421, grey, sound), coded by ffmpeg libaom-av1 at the ingest's lossy settings, G 8, 8-bit 4:2:0
neutral chroma (not the product's ingest); headless Chromium, software decode; the real series-server, loopback and the relay's LTE form;
one 4-vCPU container, relay on its own core. 200 opens, none failed.
Bytes (exact): server-written fragments add 86 B a frame and a 629-B init segment, +0.48 % on this clip.
First picture (measured, ABBA, 10 rounds a link): tie on loopback; on LTE the server's fragments came first by 14.8 ms against the
client building the init from frame 0 (A/A 5.8), and by 7.6 ms against the client taking the init from the metadata (A/A 4.4).
Whole clip: a tie everywhere. Client muxing 0.16 ms a frame. A diagnostic (not pre-registered) puts the remaining gap in frame 0's
arrival, before any muxing; the frame clock's grain is one display period (16.7 ms).
Recommendation, provisional: the client writes the fragments from the envelope, the 13-byte sequence header in the series metadata.

For the owner, in plain words: to let the browser's video element play our ultrasound frames, each frame has to be wrapped in a small
MP4 "fragment" header, plus one setup header for the whole clip. Either our server wraps them, or the page wraps what it already
receives. Wrapping costs the page about a sixth of a millisecond a frame and needs about 90 lines of code; doing it on the server
would add 86 bytes a frame on the wire, need a second stored copy of the clip or a change in the server's send path, and change the
wire, while the page still needs the plain frames for the exact picture. Measured on one clip in a headless browser, the whole clip
arrives equally fast either way; the first picture came a few milliseconds sooner with the server's wrapping on the simulated LTE link,
mostly because its setup header arrived before the first frame. Giving the page that setup header in the series' metadata closes half
of that gap; the rest (about 7 ms) is under one screen refresh and not explained. So the page should do the wrapping; a phone run
(protocol B) is what could change that.
