state: started
started: 2026-12-06 12:36 UTC
heartbeat: 2026-12-06 12:50 UTC
by: gg97csX5
outputs: claude/us-element 087709f04 (ingest step); the probe pending
## Resume
Read: us-element.md section 5 (claude/us-element 419c88f01), lab/devices/hwdecode*.js (on main already), ingest.py lossy(), ingest_coded.py.
Plan: (1) ingest.py lossy honours grey8 420 (8-bit only: no --monochrome, the y4m 4:2:0 full range neutral), with tests and mutants; (2) lab/devices/hwclip.html/js + hwclip-worker.js: a clip decoded in order per acceleration, ABBA, the paced run, formats, exactness (L: R vs source; V: software I420 U/V neutral then hardware R vs software Y), latency, ?mutate; (3) lab/devices/hwclip.sh phone|dry (adb logcat -v epoch, battery temperature each round); dry in headless Chromium.
Done: (1) at claude/us-element 087709f04: lossy honours --grey8 420; lossy_test.py claims it; mutants (always --monochrome, y4m without full range, 420 at 10 bits, grey8 dropped) each fail it.
(2)(3) pushed to claude/us-element: lab/devices/hwclip.{sh,py,html,js}, hwclip-worker.js, hwclip_test.py (gate; 8 mutants killed), README section, us-element.md section 5 commands.
Next: the whole dry entry (BUILD=... DATA=... OUT=... lab/devices/hwclip.sh dry uscine_crc1 uscine_crc2 uscine_crc3), the page mutants, the result, the review row appended, docs/lines/codecs.md. Fixtures: lab/av1/fetch_data.py lab/av1/data.json DATA uscine_crc1 uscine_crc2 uscine_crc3; coders: BUILD=... ingest/tools.sh.
## Result
