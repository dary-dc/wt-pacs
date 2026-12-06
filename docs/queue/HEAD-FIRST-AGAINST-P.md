state: started
started: 2026-12-06 08:37 UTC
heartbeat: 2026-12-06 08:48 UTC
by: xi1WWLnA
outputs: claude/modes-one (rows and a call; pending); not merged
## Resume

Claimed 2026-12-06 08:37 UTC. Plan: on claude/modes-one, read lab/modes/run.mjs, headfirst.patch, summary.mjs and the run's README at 972b5fe3b;
build the server and client as the run did; arms P, AA, F, H interleaved by lab/order.mjs on dbts_b1-q8-g8 RT LTE (15 a side) and
usb_cine_long-q8-g8 C CLEAN (9); push rows as they land; judge with summary.mjs per modes.md §6.5; count stalls per arm.

2026-12-06 08:38 UTC: run.mjs and summary.mjs on claude/modes-one count a stall, defined before any run: an RT visit whose held slice (R's 37,
T's 22) is not shown before the reader leaves it, the last given a further 10 s; a C visit with a gap over 1 s between shown frames
during the 20 s cine; or a failed visit. Rig: worktrees /home/user/ptree (972b5fe3b) and /home/user/htree (972b5fe3b +
lab/modes/headfirst.patch), each with client/transport wasm and ts built; series-server release; fixtures by
scripts/demo-series.sh /home/user/demo-series dbts_b1 usb_cine_long. If resumed: redo that setup, then the two commands under Plan.

2026-12-06 08:48 UTC: server, pack-series and both trees' client builds done. Fixtures: zenodo.org (usb_cine_long's archive) answers 504 Gateway
Time-out through the session's proxy (twice, 60 s each); retrying. dbts_b1 (IDC bucket) building. The RT LTE cell runs first.
