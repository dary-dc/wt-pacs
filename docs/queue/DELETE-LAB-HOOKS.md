state: started
started: 2026-12-06 08:21 UTC
heartbeat: 2026-12-06 08:35 UTC
by: a1bWuMfv
outputs: claude/delete-lab-hooks dbee465d3 (ten probes, four reverted; draft docs/client/evidence/lab-hooks.md); not merged
## Resume

2026-12-06 08:35 UTC: every probe committed on claude/delete-lab-hooks (see the draft page's table): kept deletions startOnNeed, recycleAtBytes,
readMin, View.tick, View's lab/ledger/check (e73b1ce97), the view worker's lab half (634c146aa); probed and reverted: survival
overrides, cfg.transport, lab_frame_cache.rs, lab_levers.rs. Running: the keep-going gate (/tmp copy of scripts/gate.sh whose run()
records a failure and goes on) on the base abc59e2c7; next on the tip, where 6b/7 are expected to break the viewer check (then reverted),
then a final keep-going gate on the green tip and the page's §The gate filled. Commands: checkout the commit, PYTHON=.venv/bin/python
bash <keep-going gate>; ingest/tools.sh not built here (6 steps skip on the base too).
