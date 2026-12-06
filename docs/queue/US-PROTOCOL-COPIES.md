state: started
started: 2026-12-06 17:06 UTC
heartbeat: 2026-12-06 17:08 UTC
by: aCAUSSYz
outputs: (none yet) claude/us-element
## Resume
Plan (17:10): one new cell in protocol A, **C (copies)**: the neighbour (`prefer-hardware`) drawn two ways in a WebGL2 worker, `copy`
(copyTo, the luma packed, `texSubImage2D` R8: our painter's path) and `frame` (`texImage2D` of the `VideoFrame`, timed itself, review
finding 5); a check pass of its own on L (readPixels, R = Y, every frame), then a 90 s paced cine on V with no readback; per frame the
call's ms on the worker thread and the bytes copied in JS; the host samples the Chrome processes' PSS each second and each thread's CPU
(`/proc/<pid>/task/*/stat`, phone over adb; headless locally), forces a collection over CDP after each cine and reads PSS after it.
Protocol B gets cell M (E against W drawn as `frame`, 90 s, the same columns), its page owed with phone.sh. Files: lab/devices/hwclip-worker.js,
hwclip.js, hwclip.py, hwclip.sh, hwclip_test.py, a CDP helper; docs/design/us-element.md §5 and §6 amendment; findings 1 and 5 of
BROWSER-DRAWN-REVIEW carried onto §2; README §The clip probe; docs/lines/codecs.md.
Commands: `BUILD=ingest/.build DATA=target/data lab/devices/hwclip.sh dry` (builds the coders first, ~10 min).
