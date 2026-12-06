state: started
started: 2026-12-06 09:10 UTC
heartbeat: 2026-12-06 10:05 UTC
by: f6m3TgW7
outputs: claude/us-element f76235424 (protocol a137105cf, probe)
## Resume
Done: protocol (a137105cf, docs/video-containers/evidence/element-colour-match.md); lab/element colour.py, colour.html, colour.mjs, colour_score.py (f76235424); smoke run on uscine_crc1 in Chromium green.
Campaign run (rows pushed, lab/element/rows/element-colour-2026-12-06); captures in /home/user/data/cm-run, lost with the container. Next: score, write §2-4. Rerun: fixtures by OUT=/home/user/data/av1 lab/av1/fetch_data.sh uscine_crc1 usrgb_crc usrgb_apollo; forms by lab/av1/.venv/bin/python lab/element/colour.py DATA FORMS SETS; campaign by NODE_PATH=/opt/node-tools/node_modules node lab/element/colour.mjs FORMS RUN 2 chromium,firefox (Firefox via PLAYWRIGHT_BROWSERS_PATH, lab/element/README.md); score by colour_score.py FORMS RUN; then evidence sections 2-4. usb_cine_rgb's 1.5 GB archive timed out (504) at zenodo.
## Result
