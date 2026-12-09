# US-ELEMENT-DEMO-MODES-REVIEW

state: started
started: 2026-12-09 03:46 UTC
heartbeat: 2026-12-09 03:47 UTC
by: A7ogXt2s
outputs: (none yet)
## Resume
Claimed. Next: check out claude/us-element-play at 835ca8337, read the diff from 9538069d3, open and step the three arms headless
(rules.mjs, the switch off by default), findings here.
2026-12-09 03:47 UTC: the product diff 9538069d3..835ca8337 read (element-page.js, viewer.js, rules.mjs); reading notes kept for the
findings. Running, in the worktree of claude/us-element-play at 835ca8337: `ingest/tools.sh` (aom, dav1d, OpenJPH), `cargo build
--release -p series-server -p pack-series`, then `NODE_PATH=$(npm root -g) node lab/element/paths/rules.mjs`, then the three
arms by hand on the ramp (scratch Playwright script). If stalled: rerun those three, then the findings.
## Result
