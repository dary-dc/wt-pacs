state: done
started: 2026-12-27 05:12 UTC
heartbeat: 2026-12-27 05:22 UTC
by: JNJzEuD1
outputs: claude/cubic-queue-cap 22ef91cb6 (cubic-on-a-deep-queue.md §7, model, drain_misses.py), PR 1045 draft, not merged

## Resume

2026-12-27 05:22 UTC: §7 pushed (22ef91cb6): none; next: scratch merge onto release-gather-13 for the line-doc size, gate --quick, then done
2026-12-27 05:19 UTC: model + reader pushed (cb97f6cc80): A loses NB500 in the model (35-43% vs C 42-56), B = the reset's sizing; the trial's misses mostly +7 ms = QUICHE's 1/4 min_rtt ack delay. Next: §7 of docs/transport/cubic-on-a-deep-queue.md, §5/§6, design.md line, line doc
2026-12-27 05:17 UTC: found (from the run's drain lines, derived): misses sit at +6.6-8 ms = 1/4 of the least in sparse read rounds (<32 pkts), neither change touches it; next: two-flow model for NB500 in docs/transport/cubic-on-a-deep-queue.py, then §7 of the page
2026-12-27 05:13 UTC: claimed; reading the page, the run, the review's B1; next: the round model for the two changes, a section in docs/transport/cubic-on-a-deep-queue.md (not §The run, which RUN-FIX owns)
2026-12-27 05:12 UTC: claimed. Next: the brief.

## Result

None: no rework of the deep-queue cap is taken (theory, with the trial's measured drain lines); `docs/transport/cubic-on-a-deep-queue.md` §7 on `claude/cubic-queue-cap` at 22ef91cb6 (PR 1045, draft, not merged).
Fixtures: the trial's raw rows (`lab/cubic-queue-cap/rows-{viewer,long}-2026-12-27.jsonl`, relay, ≤ 30 Mbit/s, no phone), read by the new `lab/cubic-queue-cap/drain_misses.py`; NB500 by the round model's new shared queue (`shared()` in `cubic-on-a-deep-queue.py`: one flow against one Cubic, fluid tail drop, no pacing or ack delay; it ranks, does not size: −10 points for the built rule against the trial's −16).
A (no cap until a read passes): still loses NB500 in the model (34.9–42.7 % against cubic-restart's 41.8–55.9 %, worse than the built rule); no change on R1D, K1, R2I, whose first read passed in 14, 12, 14 of 16 visits (M).
B (drain from the last round's rate): every let-go's second read is already so sized by §1's reset and still missed, so it removes none (theory); no change on NB500 or STEP-RTT.
Found (derived from M, source quoted): most misses are +6.8–8 ms on a 26.4 ms least (+2.2–4.4 on Wi-Fi's 10), a quarter of the least, on sparse drain rounds; QUICHE's receiver delays acks by min(max_ack_delay, 0.25 × min_rtt) after 100 packets and acks at once only every 10. §1's 1.25 × margin sits on that delay. 14 of R1D's 16 let-gos, all of K1's 14 and R2I's 16 include such a read. Consistent, not isolated (no client ack log).
No third change saves it: K1's ack-delayed reads (1.27–1.30 ×) overlap NB20's real neighbour (1.27–1.71 ×), so no margin separates them; a denser read is over the BDP on R1D's slow stretches (~9 packets) and NB20 (24).
design.md's deep-queue line and the transport line doc updated. Gate not run: its prerequisite step stops on the missing WASM client build (no WASM tool in this container; `gate.log` here); its doc steps run alone pass (comment budget; links, no new unresolved; line docs ≤ 12 288 bytes on the merge onto `claude/release-gather-13`). CI not read.
For the owner: the two repairs proposed for the failed queue fix were worked through on paper and on a model; neither saves it. Beside another download the fix's self-check costs two or three seconds on a deep line whenever it runs, and most of its false alarms came from the browser's deliberate quarter-round wait before acknowledging, exactly the allowance the check gave. Nothing changes: the release keeps cubic-restart with its measured cost, a jump about 1.6–1.7 × BBR's on deep mobile queues. The deep-queue question is closed to you; reopening it needs a new design, not a rework.
