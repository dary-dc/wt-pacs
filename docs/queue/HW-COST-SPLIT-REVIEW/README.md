# HW-COST-SPLIT-REVIEW's own files

* `hwcost-test-rerun.txt`: `node lab/devices/hwcost.test.mjs --rounds 3` at `claude/hardware-table` `8fa108424`, units rebuilt from
  `ingest/tools.sh` (bytes and luma digests equal to the row's dry run), 13 of 13 PASS.
* `hwcost-glprobe.js`, `hwcost-glprobe.html`: `lab/devices/hwcost.js` with one change, an arm `prefer-software~sharedgl` whose `draw`
  uses one WebGL2 context kept for the page instead of a fresh one a run (the tool as written). `glprobe.run.mjs` drives it.
  To rerun: copy the three into `lab/devices/` of that commit, build the units, `node lab/devices/glprobe.run.mjs 4 out.jsonl`.
* `glprobe.jsonl` (rows), `glprobe-summary.txt` (per-size medians and the per-round paired differences).
