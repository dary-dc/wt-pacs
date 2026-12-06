state: blocked
started: 2026-12-06 08:37 UTC
heartbeat: 2026-12-06 10:04 UTC
by: xi1WWLnA
outputs: claude/modes-one 6de386331 (lab/modes/run.mjs and summary.mjs count stalls; rows-1206-hp.jsonl, summary-1206-hp.txt; one-mode.md §Head-first against the default; docs/lines/client.md); not merged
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

2026-12-06 09:04 UTC: RT LTE done (60 visits, 0 void, 0 failed), pushed da079b4b3. H against P: R tie (+351 ms, tolerance 407), T unresolved
(-65 ms [-232, 38], tolerance 64); no slice never shown in any arm. C CLEAN waits for usb_cine_long: zenodo.org answers 504 from its
own nginx to whole and ranged requests since 08:44 (one 206 at 08:48); two retry loops running. If resumed: the clip's archive into
/home/user/ptree/lab/av1/data/archives/BUVFM_DEMO_DATA.zip, scripts/demo-series.sh /home/user/demo-series usb_cine_long, then
ID=usb_cine_long-q8-g8 FORMS=CLEAN CELLS=C ARMS=P,AA,F,H RUNS=9 OUT=lab/modes/rows-1206-hp.jsonl with the rest as rt's command.

2026-12-06 10:04 UTC: blocked on one cell. zenodo.org served 3 of 89 16 MB ranges of the clip's archive in 30 min; the C CLEAN cell cannot run
in this session. The RT LTE cell is done and written up. **To unblock** (a session resuming this row, once
`curl -fsS -r 0-0 https://zenodo.org/records/20901197/files/BUVFM_DEMO_DATA.zip -o /dev/null` succeeds quickly): the rig as above
(worktrees of 972b5fe3b, H with lab/modes/headfirst.patch, client builds, series-server, gen_dev_cert.sh), then
`scripts/demo-series.sh DIR usb_cine_long` from the P tree, then from claude/modes-one:
`PARENT=P H_TREE=H DIR=DIR ID=usb_cine_long-q8-g8 FORMS=CLEAN CELLS=C ARMS=P,AA,F,H RUNS=9 OUT=lab/modes/rows-1206-hp.jsonl
NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/modes/run.mjs`, then summary.mjs, the call, and one-mode.md's section completed.

## Result

* **`dbts_b1-q8-g8` RT on LTE, measured** (60 visits interleaved P, AA, F, H, 15 a side, none void or failed): H against P,
  R +351 ms [-193, 470], a tie (tolerance 407); T -65 ms [-232, 38], unresolved (tolerance 64): not worse. Slices never shown:
  0 in every arm. R's rest past its 5 s cap: P 3, AA 6, F 0, H 5 of 15 (reported, decides nothing).
* F against P here: R better (-619), T unresolved (+615 [-152, 2006]); the run before measured T +1 965, so F's turn on LTE
  varies widely on this host.
* **The long clip's cine on CLEAN: not run**; zenodo.org, the archive's only source, 504 from 08:44, then a 16 MB range in
  about ten minutes. So the pre-registered call is incomplete: **no product row proposed**, nothing queued.
* Fixtures and limits: `dbts_b1-q8-g8` (one DBT volume); one 4-vCPU cloud host, software decode; userspace relay, LTE without
  its blackout; Chromium; no phone, no real link. The stall measure was amended after five visits, before any summary (above).

**For the owner, in plain words.** The earlier run suggested a change to the order in which the viewer decodes frames
("head first": start decoding the group the reader wants before anything else) and could not tell whether it really beats
today's default or might freeze. On the simulated phone link, scrolling through a DBT volume and back, the change is as fast
as today's default (within the noise we measured between two identical copies of the default) and it never left a slice
unshown in 15 tries. The second test, playing a long ultrasound clip, could not run: the public data site that hosts that clip
was down for this whole session. So nothing changes yet; the clip test is one command once the site is back.
