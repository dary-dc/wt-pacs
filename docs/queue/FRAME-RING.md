state: started
started: 2026-12-03 15:13 UTC
heartbeat: 2026-12-03 15:34 UTC
by: fRiY5GC6
outputs: claude/frame-ring 81c6ac6d8 (from claude/memory-churn 0299a59c7)
## Resume
Pushed: claude/frame-ring 81c6ac6d8, the port behind `pixels: "slots"` (named slots, not ring: the glossary's `ring` is io_uring's and
the transport has a wire-buffer ring) with tests, 14 mutants each caught (mutant list: /tmp scratch, to go into the page). Branched from
claude/memory-churn, so transferred frames are the default under it and the step before the slots.
Next: (1) docs/client/evidence/frame-slots.md, the owner's page, with predictions before data; (2) fixtures: scripts/demo-series.sh
/home/user/demo dbts_b1 dbts_a1 (needs meson+ninja in a venv, BUILD/DATA/PYTHON env); (3) the rig lab/viewer/frame-slots.mjs from
memory-churn.mjs serving three trees (release c5b811b9b, memory-churn 0299a59c7, this branch with pixels slots, twice for the A/A),
cells: dbts_b1-q8-g1 cine 30 s, dbts_a1-q8-g1-cut cine 30 s, and the sawtooth scroll (?trace=sawtooth&post=) on dbts_b1-q8-g1.
