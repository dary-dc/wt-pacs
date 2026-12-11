state: started
started: 2026-12-11 16:33 UTC
heartbeat: 2026-12-11 17:08 UTC
by: FEY6wyos
outputs: claude/bbr-filter-fix (from claude/bbr-cost a22d0bf4a): 82b5c2e05 (the patch, the flag, the trace), ace607af4 (the rig)
## Resume
2026-12-11 17:08 UTC: run done, 180 rows (claude/bbr-filter-fix 8e43de0bf); verdict-1211.txt: void by the rule (AF's estimate never fell in 18 visits). Next: the gate, bbr-cost.md §7, the line doc, the Result.
2026-12-11 16:46 UTC: smoke (3 visits, LOSS J1, not counted) showed the trace and both banners; counted run started 16:44 UTC (`bash /home/user/bf/run.sh`), rows on claude/bbr-filter-fix 85a5d79ac as they land; verdict by `python3 lab/bbr-filter/verdict.py lab/bbr-filter/rows-1211.jsonl`.
2026-12-11 16:44 UTC: the rule below committed before any row. Built: the carried patch `patches/quinn-proto-0.11.19-bbr-every-sample.patch` (its 3 tests pass in the crate with its dev-dependencies), `--bbr-every-sample` (lab-levers), the trace's `estimate` and `sample`; fixtures dbts_b1, dbts_b1-q8-g8 in /home/user/bf/demo-series; the server building in /home/user/bf/srv (log.patch) into /home/user/bf/tgt. Next: a smoke (not counted), then the counted run: `BIN=/home/user/bf/tgt/release/series-server TREE=/home/user/bf/client DIR=/home/user/bf/demo-series FORMS=LOSS,DEEP18,JIT CELLS=J1,J3,K,X ARMS=AB,AA,AF RUNS=5 OUT=<branch>/lab/bbr-filter/rows-1211.jsonl NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/bbr-filter/run.mjs` from the branch's worktree; a resume rebuilds with `R=/home/user/bf A=<commit> bash lab/bbr-filter/build-rig.sh` and continues with FIRST= the next round.

## Theory and rule (written before any row)

**The intervention** (`docs/transport/bbr-cost.md` §3 re-ranked item 1, option 3). quinn 0.11.19 `bw_estimation.rs` offers its
10-round max filter only samples above its maximum (`if !app_limited && self.max_filter.get() < bandwidth`), so no sample ever
expires. The patch, behind `--bbr-every-sample`, offers every non-zero sample that is not app-limited, and an app-limited one
only above the maximum: `bandwidth > 0 && (!app_limited || max < bandwidth)`. The second half is BBRv1's own rule
(draft-cardwell-iccrg-bbr-congestion-control-00 §4.1.1.5, *theory until quoted in the verdict*); the `bandwidth > 0` guard is
ours: after an ACK frame's first packet quinn's `ack_rate` is 0 (`bbr-cost.md` §2 m2), and a window of zeros would empty the
filter. One binary for all arms (this branch, log.patch, `telemetry lab-levers`); the release's code is `claude/release-v0`
`54d92c0b6`, which this branch's base carries unchanged.

**Arms**: AB the release (`--congestion bbr`), AA the release again (the noise floor), AF AB with `--bbr-every-sample`.
**Forms** (`lab/bbr-filter/run.mjs`, the relay in userspace): LOSS (20 Mbit/s, 20 ms each way, 200 packets, GE 1 % in bursts
of 3.5), DEEP18 (18 Mbit/s, 23 ms each way, 800 ms FIFO), JIT (the October jitter form, `controller_browser_cells.sh jitter20`:
20 Mbit/s, 40 ms each way, 200 packets, ±20 ms ordered). **Cells** J1, J3, K, X. Williams order (`lab/order.mjs`) per form and
cell, 5 rounds: 180 visits. Fixture dbts_b1-q8-g8 with its exact series dbts_b1.

**Check 1, by intervention, first** (its prediction, `bbr-cost.md` §5): under AB and AA, (a) every blown visit shows an
estimate above 2× the link (LOSS and JIT 5 MB/s, DEEP18 4.5 MB/s) and (b) no calm visit does. A visit is **blown** when the
server's `lost_bytes` > 1 MB (the page's classification; overflow from the relay's tally reported beside it). If (a) fails
in more than one blown visit, the estimate's jump is not the cause and AF's reading counts for nothing toward the cause,
said so.

**Firm differences, checked before any verdict** (theory makes them certain; a run that does not show them is void): under AB
and AA the estimate never falls within a connection (`decreases` = 0 in every visit); under AF it falls at least once in
every visit whose fill lasts over 1.5 s (10 rounds at LOSS's ~100-150 ms srtt); the banner of each arm names
`congestion=bbr`, and AF's adds `bbr_every_sample`.

**Predictions (theory)**: on LOSS, AF has fewer blown visits than AB (a high sample still made, m2, but it lives ≤ 10 rounds:
`over2xMs` per AF visit ≤ ~1.5 s against the rest of the connection under AB), and AF's bytes lost per visit fall; AF's time
ties AB's in calm visits and beats AB's blown ones. On DEEP18 (no random loss, deep queue): a tie in time and bytes. On JIT:
a tie in time (the filter's max over 10 rounds still reaches the link; no min-RTT cap to ratchet, unlike the retired bound);
a risk named: if jitter's low samples dominate a 10-round window, AF under-estimates and fills slower there.

**The rule.** Per form and cell: AF/AB ratio of medians, with a bootstrap 95 % interval, for the fill (`fillMs`), the jump
(`jumpMs` in J1, J3, K), K's `refillMs`, and X's `exactMs`; the noise floor is the larger of 30 ms over AB's median, 5 % and
|AA/AB − 1|. AF **helps** where its ratio is below 1 − floor and the interval's top is under 1, **costs** where above 1 + floor
and the bottom is over 1, else a **tie**; fewer than 4 kept visits (the relay's VOID guard) makes that reading **provisional**.
Timings from kept visits only, bytes from all. **Wire**, per form, pooled over the four cells (20 visits per arm): blown visits
AF against AB+AA pooled (40), one-sided Fisher exact p < 0.05 is **fewer blown visits**; the median `lost_bytes` and
`udp_tx_bytes` AF/AB per form and cell beside it. **Verdict**: AF is **the filter fix worth carrying to the host plan** where
check 1 holds, the firm differences show, it has fewer blown visits on LOSS, and it costs nowhere (no form × cell × measure);
anything else is said as it fell. Nothing is adopted here.

**Never claimed here**: a real link, a phone, a radio, the lab host and its profiles (§4's predictions stay theory); one DBT
volume; the container's userspace relay and its 4 CPUs (servers and browser on 0-2, the relay on 3); the telemetry build's
per-batch trace cost, the same in every arm.

## Result
