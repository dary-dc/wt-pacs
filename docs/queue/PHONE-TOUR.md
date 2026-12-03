state: started
started: 2026-12-03 21:08 UTC
heartbeat: 2026-12-03 21:09 UTC
by: PR5mfMud
outputs: claude/phone-tour (from main cf8e0176a; claude/view-feel and claude/memory-churn merged, docs/lines/client.md's conflict kept both), 1e14b86f0
## Resume
Pushed: the branch and its two merges. claude/lossless-stays not merged (its review not done): the command that adds it goes in the README.
Design: one tab; lab/devices/tour.html is the walk (cards, the thin line above the picture, the store emptied before each part), the viewer
in an iframe under it with a tour hook (lab/viewer/levers.js ?tour=) that runs the part's steps and posts what the open measured; one
series-server --root over demo-series and release_round.py's page host; lab/devices/tour.sh phone|desktop|dry [--parts].
Series: scripts/demo-series.sh demo-series dbts_b1 uscine_crc1, then lab/devices/feel/series.sh's q24 step (log target/series-build.log).
Next: write tour.html/tour.js/tour-page.js/tour.py/tour.sh, the dry walk, screenshots into docs/queue/PHONE-TOUR/.
