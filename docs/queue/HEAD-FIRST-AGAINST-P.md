state: started
started: 2026-12-06 08:37 UTC
heartbeat: 2026-12-06 08:52 UTC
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

2026-12-06 08:52 UTC: RT LTE running since 08:51 (rows to lab/modes/rows-1206-hp.jsonl, pushed at the cell's end). **Amendment to the stall
measure, written after 5 visits and before any arm's summary**: the row's `stall` lists R's 37 when its 5 s cap ran out, which
happened in AA's and H's first visits, i.e. a slow wait on LTE, not a slice never shown. The call's stall is the brief's literal
"never shown": T's rest slice (22) unseen after the 5 s cap and a further 10 s, or a failed visit; on C, a gap over 1 s. R's capped
rest is reported beside it, per arm, P and AA included, and decides nothing. zenodo.org still 504/timeouts; curl retrying.
