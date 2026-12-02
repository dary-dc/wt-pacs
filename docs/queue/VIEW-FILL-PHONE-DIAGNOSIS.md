state: started
started: 2026-12-02 03:07 UTC
heartbeat: 2026-12-02 03:11 UTC
by: JZ57YPDD
outputs: claude/view-fill-phone (to come)

## Resume

Done so far (pushed here): the 11-22 cell 2 rows and round 2's cell 3/D rows read with conc.py (decoder occupancy) and
stat.py (renderer CPU and faults from adb's /proc stat); the code at 3dbe295a3 (11-22) and the overlap of PR 447 read.
Next: a cloud check of the read-back's copies (fresh vs reused copyTo buffer, copyTo straight into the frame's
SharedArrayBuffer) in headless Chromium; then the section in docs/decode/README.md on claude/view-fill-phone (from
claude/eval-release), docs/lines/codecs.md, and the result. Commands: python3 conc.py <beacon.jsonl> <cell>;
python3 stat.py <out/adb dir> <beacon.jsonl...> (claude/phone-run-2 docs/phone-rows/raw/).

## Result
