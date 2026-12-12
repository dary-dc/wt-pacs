state: done
started: 2026-12-12 13:46 UTC
heartbeat: 2026-12-12 15:24 UTC
by: 9J5t3U9N
outputs: claude/bbr-start 6ccd334cd (from claude/bbr-rate-sample 72beb0d84): patches/quinn-proto-0.11.19-bbr-upstream-sample-rounds.patch and -bbr-nominal-start.patch (lab flags --bbr-upstream-sample-rounds, --bbr-nominal-start-rounds, off by default, each requiring --bbr-delivery-rate), arms AH and AS in lab/bbr-filter/run.mjs, verdict.py --start and --start2, trace.mjs's bytes in flight, tests and lab/bbr-filter/mutants-start.txt; rows, banners and verdicts lab/bbr-filter/*-start-1212*, *-start2-1212*; docs/transport/bbr-cost.md §10, docs/lines/transport.md; no PR (none named), nothing merged or adopted
## Resume
2026-12-12 15:24 UTC: done. `scripts/gate.sh --quick` GATE OK (920 s) on 6ccd334cd, the gate naming its skips (the DICOM ingest and its checks,
the decoders' rebuild and absence checks, the audit, the native window and the rest it lists). Nothing to resume.
2026-12-12 15:19 UTC: step 2 done (384 visits, verdict-start2-1212.txt), bbr-cost.md §10 and the transport line pushed (claude/bbr-start 6ccd334cd); scripts/gate.sh --quick running on /home/user/bs. Next: the gate's outcome, the Result, state done, DONE.log.
2026-12-12 14:40 UTC: step 2 running, 101 of 384 visits pushed (claude/bbr-start); a resume adds FIRST=<next round> to the rule's command.
2026-12-12 14:29 UTC: step 1 done, verdict **holds** (lab/bbr-filter/verdict-start-1212.txt, 180 visits). Step 2 built (05c1bbc1f, the
binary /home/user/rs/bin-start2, sha256 in lab/bbr-filter/banners-start2-1212.json); its rule below, committed before any of
its rows. Next: the run (command in §Step 2's rule), rows pushed as they land; then the verdict, bbr-cost.md §10, the line doc.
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

1. **Step 1, the cause by intervention: holds** (rule before the rows; 180 visits, LOSS and DEEP18 x J1 and X x 15 rounds, 59
   `VOID`; `verdict-start-1212.txt`). The patch with quinn's own reading leading its first 10 rounds (AH) helps against the patch
   alone (AR) on the first picture x0.930-0.939 (three of four readings, the fourth x0.950 a tie) and the exact frame x0.878 and
   x0.915, costs nowhere, and ties the release (AB) on all six start readings. The lossy connection's bytes in flight in its first
   500 ms: AB 372 / 359 kB, AH 398 / 359, AR 215 / 232 (**measured**). The release's early over-reading carries the ~0.1 s.
2. **Step 2, a start from the BBR draft's nominal bandwidth** (initial window / RTT, quoted; the window's target for 10 rounds;
   384 visits, CLEAN, LOSS, DEEP18, JIT x J1, J3, K, X x 8 rounds, 45 `VOID`; `verdict-start2-1212.txt`): **recovers the start
   cost** (AS helps against AR on 9 of the 10 start readings AR costs on, x0.87-0.93) but **is not the start to carry**: it
   costs DEEP18's J1 and J3 jumps against the release (x1.22, x1.10) and floods LOSS and JIT again, 26 and 30 of 32 visits
   blown against AR's 0 and 5 (AB 19 and 31); in flight in the first 500 ms 534 kB on LOSS against AB's 344 (**measured**).
3. Predictions: step 1's H-§9 held on time, missed on the exact connection's burst; step 2's time held, its wire missed badly
   (0-3 of 30 blown predicted on LOSS). *Derived*: the 480 000 B floor is above LOSS's and JIT's queue plus BDP.
4. Next candidate (**theory**, not queued): a start between the two (a smaller floor, fewer rounds, or the floor until the first loss).
5. **Fixtures and limits**: `dbts_b1-q8-g8` with `dbts_b1` (one DBT volume); the userspace relay on one 4-vCPU container
   (servers and browser on CPUs 0-2, the relay on 3), its timing guard voiding 104 of 564 visits (timings from 5-11 kept visits
   a reading); no AA arm (floor 30 ms or 5 %); headless Chromium, software decode, the `telemetry` build; ten rounds from quinn's
   filter window, not tuned; the patch's departures (`bbr-cost.md` §9) and the start's (§10); no host, phone or real link: the
   relay's link binds every reading, nothing past it is claimed.
6. Owner decision: none (nothing adopted).

**For the owner, in plain words**: the corrected speed reading stops BBR flooding lossy links but made each new connection's
first picture and lossless frame about 0.1 s (6-9 %) slower. The theory was that the release's wrong, too-high early reading
happens to let a new connection send more at once. I tested that directly: same corrected reading, but for its first ten round
trips it uses the release's reading. The first picture and the lossless frame came back to the release's speed exactly, so the
theory is right. Then I tried the clean version the BBR authors specify: start as if the link carries the initial window every
round trip, without waiting for a reading. It also gets the 0.1 s back, but it sends about half a megabyte at once, more than
the lossy and jittery test links can queue, so the floods come back (26 of 32 visits lost over 1 MB on the lossy link, against
none with the corrected reading alone), and jumps on the deep-queue link get 10-22 % slower. So neither is ready: the speed
comes from the size of the first burst, and the next thing to try is a smaller or shorter start between the two.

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

## Step 2's rule (written 2026-12-12 14:29 UTC, before any of its rows; step 1 held)

**Step 1's verdict** (180 visits, 59 void; `verdict-start-1212.txt`): **holds**. AH helps against AR on the first picture in
LOSS J1, LOSS X and DEEP18 X (0.930-0.939) and on the exact frame on both forms (0.878, 0.915), DEEP18 J1 a tie at 0.950;
costs on none; AH ties AB on all six start readings. The first 5 rounds alone (provisional) gave the same word.

**The start (source, quoted verbatim, draft-ietf-ccwg-bbr-06, fetched 2026-12-12)**: "When a BBR flow starts it has no bw
estimate (bw is 0).  So in this case it sets an initial pacing rate based on the transport sender implementation's initial
congestion window ("C.InitialCwnd", e.g. from [RFC6928]), the initial C.srtt after the first non-zero RTT sample, and the
initial pacing_gain:" … "nominal_bandwidth = C.InitialCwnd / (C.srtt ? C.srtt : 1ms)" … "C.pacing_rate =
BBR.StartupPacingGain * nominal_bandwidth"; and "if (BBR.full_bw_reached || rate > C.pacing_rate)" "C.pacing_rate = rate"
(the rate is not lowered before the pipe is full). **Built** (`patches/quinn-proto-0.11.19-bbr-nominal-start.patch`, lab flag
`--bbr-nominal-start-rounds 10`, requiring `--bbr-delivery-rate`): quinn's pacer reads the window, not the pacing rate
(`bbr-cost.md` §2), so the nominal bandwidth goes where the estimate sizes the window: for the first 10 rounds BBR's window
target is sized from max(estimate, initial window / min RTT), i.e. at least `cwnd_gain` x the initial window (480 000 B);
Startup's exit still reads the measured estimate, as the draft's full-pipe check reads bw. Departures, named: min RTT for
the draft's first srtt; a round count, not the draft's full_bw_reached, ends it; the window, not a pacing rate, carries it.

**Arms** (Williams order, `lab/order.mjs`): **AB** the release, **AR** the patch (`--bbr-delivery-rate`), **AS** the patch with
the start; one binary at `claude/bbr-start` 05c1bbc1f with log.patch and `telemetry,lab-levers,lab-classify`. **Forms**
CLEAN, LOSS, DEEP18, JIT; **cells** J1, J3, K, X; **8 rounds** (5 asked by the brief's earlier rows; 8 because step 1's
relay voided a third of its visits): 384 visits. Command: `cd /home/user/bs && BIN=/home/user/rs/bin-start2
TREE=/home/user/rs/client DIR=/home/user/rs/demo-series FORMS=CLEAN,LOSS,DEEP18,JIT CELLS=J1,J3,K,X ARMS=AB,AR,AS RUNS=8
OUT=lab/bbr-filter/rows-start2-1212.jsonl NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/bbr-filter/run.mjs`; read by
`python3 lab/bbr-filter/verdict.py lab/bbr-filter/rows-start2-1212.jsonl --start2 lab/bbr-filter/banners-start2-1212.json`.

**Firm differences** (`start2_firm`; a run that breaks one is void): one binary; banners `congestion=bbr` for all, AB without
`bbr_delivery_rate`, AR without `bbr_nominal_start_rounds`, AS with `bbr_nominal_start_rounds=10` and without the hold; AR's and
AS's traces have taken samples in every visit; under AS no taken sample above 3x the link off JIT (the start leaves the
sample alone).

**Readings.** AR/AB, AS/AB, AS/AR per form and cell: `firstShown` and `fillMs` (every cell), `jumpMs` (J1, J3, K), `refillMs`
(K), `exactMs` (X); the words, floor and provisional mark as step 1. Per arm and form, not ruled: the estimate at 250, 500,
1000 ms and its peak, bytes in flight in the first 500 ms, blown visits (> 1 MB lost), lost and sent bytes.

**Verdict.** The start readings are `firstShown` in every form and cell and `exactMs` in X (20). If AR costs against AB on
none, the start's recovery is not read. Else **the start recovers the start cost** if AS helps against AR on at least half of
the start readings AR costs on and costs against AB on no start reading; **does not** else, each named. **AS is the start worth
carrying to the host plan** only if it costs against AB on no reading of the run and has fewer blown visits than AB on LOSS
and on JIT (one-sided Fisher p < 0.05 each). Nothing is adopted.

**Predictions (theory, before the rows).** AS's start like AH's: first picture and exact frame tie AB, help against AR on
LOSS and DEEP18. CLEAN: the start's 480 000 B target is over its 300-packet queue's 360 000 B plus its ~22 kB BDP (*derived*;
*corrected before any row*, this line first read "under"), so if Startup ends inside the 10 rounds (~20 ms at CLEAN's RTT)
AS may drop bytes there; time ties. The wire: AS's blown visits on LOSS between AR's 0 and AH's 3 of 30 (its floor ends at round 10
as AH's hold did, and is bounded by 2 initial windows where AH followed quinn's reading up to 4.85x the link); on JIT, AR's
fill and jump helps (§9) kept. **Expected: the start recovers; carried only if JIT's and LOSS's blow-ups stay off.**

**Never claimed here**: a real link, a phone, the lab host; one DBT volume; the userspace relay on a 4-vCPU container; the
`telemetry` build; the patch's departures (`bbr-cost.md` §9) and the start's named above.
