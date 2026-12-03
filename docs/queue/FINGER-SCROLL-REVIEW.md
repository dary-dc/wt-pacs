state: started
started: 2026-12-03 22:52 UTC
heartbeat: 2026-12-03 22:59 UTC
by: Kwvb4YmR
outputs: (none yet)
## Resume
Read: the diff release-next...finger-scroll 4f32109c4 (touch.js, viewer.js, index.html, README, evidence). Probes of touch.js in node (fake pointer events, the test's rig):
zigzag never leaps; a pinch's leftover finger does nothing; a cancelled pinch finger likewise; a pen is the mouse's; one-slice series still.
Found (M1, measured in the rig): a lifted flick's trail keeps walking toward the hand's slice after another input moved the slice (slider, key, wheel, cine): jumped to 200, it walked back to 100.
Merged tree local: release-next db1802116 + finger-scroll = 8fb744110 (clean, not pushed). Installing README prerequisites (wasm-pack, openjph, xxh3, .venv).
Browser probe ran (280 grey slices, 412x915 touch via CDP): M1 reproduced in the page (slider set to 250 during a flick's trail, it settled at 100); edge cancel, rotation, drag from button/slider, pinch-to-one, zigzag (0 leaps) all as designed. Sources re-read (Cornerstone3D c0fb7309, AOSP ViewConfiguration and config.xml): verbatim.
Running: PYTHON=.venv/bin/python scripts/gate.sh --quick on 8fb744110 (after client/transport/wasm/build.sh and git fetch --unshallow).
Next: finger-check.mjs; a browser probe (edge cancel, rotation, page scrolled, drag from slider/button, M1 in the page); verdict; merge if no blocker.
