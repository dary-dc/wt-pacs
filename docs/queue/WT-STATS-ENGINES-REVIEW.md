state: started
started: 2026-12-06 21:10 UTC
heartbeat: 2026-12-06 21:12 UTC
by: EeAY7Rza
outputs: findings in this file
## Resume
Claimed. Next: read WT-STATS-ENGINES's diff on claude/preview-vs-preview (933000929, f2991f188) blind to its verdict, re-fetch sources, rerun the probe.
Step 1 done (sources re-fetched: every sha256 prefix of §13.3 checked; findings in the Result once written). Next: rerun lab/wt-stats/probe.py on the engines present (git show f2991f188:lab/wt-stats/probe.py; needs target/release/series-server).
Probe rerun in progress: series-server building (CARGO_TARGET_DIR outside the tree); engines fetched: Chrome for Testing 159.0.8154.59 (today's stable build, not the row's .33) and 160.0.8195.7, Firefox 161.0.1 (sha256 matches the archive's SHA256SUMS), Chrome for Testing 158.0.8127.88 preinstalled.
