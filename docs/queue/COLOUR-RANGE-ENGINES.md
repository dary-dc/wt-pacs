state: started
started: 2026-12-06 23:41 UTC
heartbeat: 2026-12-06 23:45 UTC
by: VvAkzspJ
outputs: claude/us-element 90bf0d495 (lab/element/range.py)
## Resume
Done: `lab/element/range.py` (90bf0d495 on claude/us-element): 14 grey forms (8-bit full and limited, 10-bit limited and full; description in the sequence header or not; colr full/limited/none), bytes and each form's coding error. Sources survey running in a subagent (scratchpad, not pushed). Next: lab/element/range.html + range.mjs (element and WebCodecs captures, headless Chromium and Firefox; Firefox via `PLAYWRIGHT_BROWSERS_PATH` as lab/element/README.md), then §5 of `docs/video-containers/evidence/element-colour-match.md`. Run: `OUT=target/data lab/av1/fetch_data.sh uscine_crc1 && lab/av1/.venv/bin/python lab/element/range.py target/data target/range`. WebKit does not launch here (host libraries missing).
