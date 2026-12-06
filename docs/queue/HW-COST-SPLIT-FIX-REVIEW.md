state: started
started: 2026-12-06 21:37 UTC
heartbeat: 2026-12-06 21:54 UTC
by: vYgRzZ9Z
outputs: findings in this file and docs/queue/HW-COST-SPLIT-FIX-REVIEW/; nothing merged
## Resume
Claimed 2026-12-06 21:37 UTC. Reviewing git diff 8fa108424 471c46efa on claude/hardware-table: B1 by code and a probe, the ~use mutant, F2-F8 in §22, §22.4 table from its rows.
2026-12-06 21:38 UTC: done: the six new source files re-fetched at 157.0.8103.79, sha256 prefixes equal, every new quote at its line (and codec_output_buffer_renderer.cc's front-buffer render waits); §22.4's table, intervals, formats, exact counts and the four mutants' shifts reproduced by recompute.py (this folder) from the raw rows. Next: units built (ingest/tools.sh into the scratchpad, running), hwcost.test.mjs rerun, then the findings. Commands: BUILD=<dir> ingest/tools.sh; python3 lab/devices/make_cost_units.py <dir>; node lab/devices/hwcost.test.mjs --rounds 2.
2026-12-06 21:54 UTC: units rebuilt byte-identical (meson and xxhash pip-installed); hwcost.test.mjs --rounds 2 rerun, 15 of 15 PASS, the use mutant killed (test-rerun.txt). Found from the source: texSubImage2D from a VideoFrame never takes the GPU-to-GPU path §22.1 step 10c cites (webgl_rendering_context_base.cc :6583-6588 needs kTexImage2D), so the fixed draw times another path; probing texImage2D against texSubImage2D (uploadprobe.*, this folder). Next: the probe's rows, then the result.
