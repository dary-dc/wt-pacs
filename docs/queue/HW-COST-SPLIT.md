state: started
started: 2026-12-06 19:26 UTC
heartbeat: 2026-12-06 19:41 UTC
by: CjR57E2R
outputs: claude/hardware-table c803109d1 (the tool: lab/devices/hwcost.{html,js,mjs}, hwcost.test.mjs, make_cost_units.py); hardware.md §22 in progress
## Resume
Claimed 19:26:52, about 2.5 min before the 20-minute quiet of claude/hardware-table (last push 19:09:23) had passed; nothing moved on the branch between, so no input was missed.
Done: the sources read (see §22.5 of hardware.md once pushed); the tool pushed at c803109d1; the units built in the scratchpad (aomenc 3.15.1, dav1d 1.5.4 via ingest/tools.sh). A first dry run showed the mutants compared against a separate baseline run too noisy (software b moved 2-3 ms/MP between runs), so each mutant became an arm interleaved with the arm it mutates (arms=prefer-software,prefer-software~fixed); that dry run is running.
Next: the dry run's rows into docs/decode/hardware-cost/dry-run-2026-12-06/, §22.4 filled, push; lab/devices/README.md a paragraph; docs/lines/codecs.md one entry; status done.
Commands: BUILD=<scratch>/build ingest/tools.sh; python3 lab/devices/make_cost_units.py $BUILD; node lab/devices/hwcost.test.mjs --rounds 2 --out DIR
## Result
