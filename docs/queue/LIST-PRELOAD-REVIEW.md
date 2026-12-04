state: started
started: 2026-12-04 14:06 UTC
heartbeat: 2026-12-04 14:17 UTC
by: LPj4PH31
outputs: (pending) findings here
## Resume

Claimed 2026-12-04 14:06 UTC. Next: read docs/client/evidence/list-preload.md and claude/list-preload 95ae66867 against its base 1d02a7188; check by the brief.
Since (2026-12-04 14:08 UTC): read the evidence, the diff (1d02a7188..95ae66867) and the harness; list.test.mjs passes; codeOf's 37 files all in deploy/web-files.sh's set (ts/dist built by the image). Running: ingest/tools.sh into /home/user/ibuild and cargo (series-server, pack-series), nginx installed. Next: a probe on the harness's setup with nginx's access log on: what a cold viewer fetches (workers included) against codeOf; a one-series cold direct open with and without the two preloads; a list visit's bytes; mutants of list.test.mjs.
Since (2026-12-04 14:11 UTC): the cell's rows re-derived from the jsonl by an independent script: every slope, paired median and sign count of §4 reproduced, both files. list.test.mjs mutated: 9 dropped-file mutants killed; 3 survive (the fetch loop emptied; strip.js or painter.js added to VIEWER_CODE). Probe written (LIST-PRELOAD-REVIEW/probe.mjs here; copy it to lab/page-open/ of claude/list-preload to run): nginx access log per arm; A: list visit bytes, the click's requests, cold direct opens; B: one-series cold direct open, release index.html against the branch's. Running: ingest build, wasm client build (gate --quick stopped on the missing WASM client). Next: run probe A, then B (8 rounds, 4 and 100 Mbit/s, 40 and 160 ms), then gate --quick.
Since (2026-12-04 14:15 UTC): probe A ran (probe-A.txt, .json: nginx's access log, no link delay): a cold AV1-view page fetches exactly codeOf's 37 files, workers' imports included; after the warm list, the click's viewer took 0 /client/ files from the server; a list visit with nothing clicked: 421 441 B of /client/ bodies against the release's 3 588. Running: probe B (one-series cold direct open, PART=B ROWS_B=... in lab/page-open/ of the branch). Next: gate --quick, then the findings.
