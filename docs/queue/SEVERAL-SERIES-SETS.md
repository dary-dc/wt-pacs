state: started
started: 2026-12-03 05:07 UTC
heartbeat: 2026-12-03 05:17 UTC
by: WJ2cijdd
outputs: claude/several-series-sets 69a0c5040 (from claude/eval-release 759e4a11a), no PR yet
## Resume
Done: the script, its tests, the WebCodecs check, the gate steps, README §Demo, `usb_cine_long` pinned (515 frames,
digest 311faef8..., its first 64 `usb_cine`'s). Running now (started about 05:19 UTC, its log /home/user/sets/demo-series/run.log in
this container, lost with it): `scripts/demo-series.sh demo-series` on all twelve sets. If this session ends, a resume
re-runs it from a container with the coders (`ingest/tools.sh`, `pip install meson`) and writes its table here; then
`PYTHON=lab/av1/.venv/bin/python scripts/gate.sh` and the draft PR into claude/eval-release.
## Result
