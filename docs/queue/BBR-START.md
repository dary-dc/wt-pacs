state: started
started: 2026-12-12 13:46 UTC
heartbeat: 2026-12-12 14:06 UTC
by: 9J5t3U9N
outputs: claude/bbr-start 6e4888b9b (from claude/bbr-rate-sample 72beb0d84)
## Resume
2026-12-12 14:06 UTC: rounds 0-4 pushed (36/60 void); rule amended: rounds 5-14 running (FIRST=5 RUNS=10). A resume restarts
from the last complete round in OUT.
2026-12-12 14:00 UTC: rule amended (the exact connection's burst), banners in lab/bbr-filter/banners-start-1212.json; the binary is
/home/user/rs/bin-start (sha256 there). Counted run started with the rule's command but BIN=/home/user/rs/bin-start; a resume adds
FIRST=<next round> and appends to the same OUT.
2026-12-12 13:52 UTC: pushed claude/bbr-start 6e4888b9b (the lever, its tests and mutants, arm AH, verdict.py --start); the rule below
committed before any row. Next: build the one server at 6e4888b9b with log.patch into the rig (/home/user/rs, client and
fixtures from `R=/home/user/rs A=72beb0d84 bash lab/bbr-filter/build-rig.sh`), banners and sha256 into
lab/bbr-filter/banners-start-1212.json, then step 1 (command in §The rule), rows pushed as they land.
## Result

## The rule (written 2026-12-12 13:52 UTC, before any row)

**Question (step 1, the cause by intervention).** BBR-RATE-SAMPLE-FIX's theory (`bbr-cost.md` §9, §9.1): the release's
early over-high reading (1.5-1.8x the link at 250 ms, `early-rate-1211.txt`) lets a fresh connection send a bigger first
burst, and that is the delivery-rate patch's ~0.1 s first-picture and exact-frame cost. Checked by switching it on and off:
**AH** = the patch with quinn's own (the release's) sample setting the estimate for the first **10 rounds**, then the
patch's filter, built alongside from the delivery-rate samples, replacing it whole (`--bbr-delivery-rate
--bbr-upstream-sample-rounds 10`, `patches/quinn-proto-0.11.19-bbr-upstream-sample-rounds.patch`); **AR** the patch alone
(`--bbr-delivery-rate`). Why 10 rounds: quinn's bandwidth filter's own window (`min_max.rs`, `window: 10`); ten rounds of at
least 40 ms cover frame 0's ~470 kB at 2.5 MB/s (about 190 ms) after the handshake (*derived*); they cover only the start of
the exact frame's ~2.15 MB (named). quinn's pacer reads the window, not BBR's pacing rate (`bbr-cost.md` §2), so "the
release's early pacing rate" is held here as the release's estimate, which sets BBR's window target and Startup's exit.

**Arms** (Williams order per form and cell, `lab/order.mjs`): **AB** the release (`--congestion bbr`), **AR**, **AH**; one
server binary built at `claude/bbr-start` 6e4888b9b with `lab/ranked-deep-cause/log.patch` and
`telemetry,lab-levers,lab-classify` (the patch is the head of `claude/bbr-rate-sample`, i.e. AR2's `<`; its flags off under
AB). **Forms** LOSS, DEEP18; **cells** J1, X; **5 rounds**: 60 visits. Fixture `dbts_b1-q8-g8` with its exact series
`dbts_b1`. Servers and browser on CPUs 0-2, the relay on 3. Command: `cd /home/user/bs && BIN=/home/user/rs/tgt/release/series-server
TREE=/home/user/rs/client DIR=/home/user/rs/demo-series FORMS=LOSS,DEEP18 CELLS=J1,X ARMS=AB,AR,AH RUNS=5
OUT=lab/bbr-filter/rows-start-1212.jsonl NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/bbr-filter/run.mjs`; read by
`python3 lab/bbr-filter/verdict.py lab/bbr-filter/rows-start-1212.jsonl --start lab/bbr-filter/banners-start-1212.json`.

**Firm differences, checked before any verdict** (a run that breaks one is void; `start_firm`): the three arms on one
binary (one sha256); banners `congestion=bbr` for all, AB without `bbr_delivery_rate`, AR with it and without
`bbr_upstream_sample_rounds`, AH with `bbr_upstream_sample_rounds=10`; AR's and AH's traces have taken samples in every
visit; **the hold took**: AH's estimate at 250 ms is at least 1.2x the link at the median visit of each form.

**Readings.** AR/AB, AH/AB and AH/AR per form and cell: `firstShown` (both cells), `fillMs` (both), `jumpMs` (J1), `exactMs`
(X): ratio of medians of kept visits, bootstrap 95 % interval; floor = the larger of 30 ms over the base's median and 5 %;
**helps** under 1 - floor with the interval's top under 1, **costs** over 1 + floor with its bottom over 1, else **tie**;
under 4 kept visits **provisional**, none **unreadable**; every reading printed. Beside them, per arm and form, the burst:
the most bytes in flight in the first 500 ms of the lossy connection and of the exact frame's connection (X), the estimate
at 250, 500 and 1000 ms (medians); blown visits (> 1 MB lost), lost and sent bytes (not ruled).
*Amended 2026-12-12 14:00 UTC, after a 3-visit smoke (LOSS X, not counted) and before any counted row*: the exact frame's connection idles
until the ask, so its first 500 ms hold only the handshake (1 389 B in flight in all three arms); its reading is the most bytes
in flight over that connection, which carries the exact frame alone (`flightMax`, `claude/bbr-start` the next commit). The
smoke's banners are the three the rule names; AH's estimate at 250 ms 2.19x the link, AR's 0.65x (one visit each).
*Amended 2026-12-12 14:06 UTC, after rounds 0-4 and before any timing was read*: the relay's timing guard voided 36 of the 60 visits
(p99 lateness over 1 ms; 2 of 60 on 12-11 with the same rig), leaving 1-3 kept visits a reading, every one provisional.
Ten more rounds (5-14, `FIRST=5 RUNS=10`, the same command and OUT) are run, and the verdict is read on all 15 rounds; the
5-round reading is printed beside it and both reported. Decided on the void count only (no time, ratio or verdict read).

**Verdict.** If AR costs against AB on fewer than two of the six start readings (`firstShown` LOSS J1, LOSS X, DEEP18 J1,
DEEP18 X; `exactMs` LOSS X, DEEP18 X), the run did not reproduce the cost and nothing is said. Else, AH against AR on the
four first-picture readings: **holds** if AH helps on two or more and costs on none of the six; **refuted** if it helps on
none (the brief: "a result that does not move the first picture counts the theory refuted"); **partly** else, each named.
Step 2 (a start that does not wait for the reading, sourced, behind the same lab flag, and the full run on CLEAN, LOSS,
DEEP18 and JIT x J1, J3, K, X) is built and run **only if it holds**; partly or refuted ends the row with step 1's verdict.

**Predictions (theory, written before the rows).** *H-§9*: AH's first picture back to AB's (AH/AB a tie, AH/AR about 0.92
on LOSS and DEEP18), its exact frame helped on LOSS at least, and AH's bytes in flight in the first 500 ms at AB's, above
AR's. *H-0*: AH ties AR everywhere (the cost is the patch's elsewhere, e.g. Startup's exit or its later rounds).
**Expected: neither firmly.** quinn's Startup grows the window by the bytes acked whatever the estimate (`calculate_cwnd`:
`self.cwnd_gain < target_window as f32` compares a gain with bytes, true once the target is not 0; *source*, read at
0.11.19), so in Startup the estimate moves the window only through Startup's exit (three rounds without 25 % growth) and the
target after it; a high early estimate exits Startup sooner with a larger target. *Derived*: the hold can move the first
picture only through that exit, so a tie would point at the exit's timing, not the burst.

**Never claimed here**: CLEAN, JIT, J3, K (step 2's run); a real link, a phone, the lab host; one DBT volume; the userspace
relay on a 4-vCPU container; the `telemetry` build; the patch's named departures (`bbr-cost.md` §9).
