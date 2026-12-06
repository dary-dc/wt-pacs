state: started
started: 2026-12-06 22:10 UTC
heartbeat: 2026-12-06 22:18 UTC
by: WY8mNTuR
outputs: claude/hardware-table 9e12c968a (tool), 2418ebbb8 (words); dry run pending
## Resume
2026-12-06 22:18 UTC: first dry run failed draw (gl 0x506: texture attached unbound, framebuffer incomplete; probe beside this file); fixed by a bind, rerun running.
2026-12-06 22:14 UTC: units built (BUILD in scratch, 2560x3328 frame 0 455345 B as before); dry run running, rows into docs/decode/hardware-cost/dry-run-2026-12-06-teximage/. If lost: rerun the commands above.
2026-12-06 22:12 UTC: pushed the tool (draw = texImage2D into one kept mutable texture a size, framebuffer attached once) and the §22.1/§22.3 words. Next: BUILD=<dir> ingest/tools.sh; python3 lab/devices/make_cost_units.py <dir>; node lab/devices/hwcost.test.mjs --rounds 3 --out docs/decode/hardware-cost/dry-run-2026-12-06-teximage/; replace §22.4's table, mark the texture-kept one superseded; status file says the 15-of-15 count.
