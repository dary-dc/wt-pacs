state: started
started: 2026-12-11 20:20 UTC
heartbeat: 2026-12-11 20:37 UTC
by: wjXGbiBP
outputs: claude/bbr-rate-sample 1673d111b (departures (4), (5) named, the claims scoped, m2, m3; run.mjs AR2, trace.mjs takenFirst250, verdict.py --rate2 and tests), feee47343 (AR2: the patch with `<`, three tests, lab/bbr-filter/mutants-rate2.txt); docs/queue/BBR-RATE-SAMPLE.md M1 and B1 corrected in place
## Resume
2026-12-11 20:37 UTC: run done (60 visits, 0 errors, 2 VOID), verdict "the start cost stays"; pushed d776e18c2 (rows, verdict),
72beb0d84 (bbr-cost.md §9.1, the transport line). `scripts/gate.sh --quick` running on /home/user/brs (after
client/transport/wasm/build.sh, fetch_openjph.sh, fetch_xxh3.sh, pip install xxhash). Next: the gate's outcome, the Result,
state done, DONE.log.
2026-12-11 20:30 UTC: both servers built (AR2's at feee47343); smoke (3 visits LOSS X, not counted): banners right, AR2 71 new
samples in the first 250 ms against AR's 34. Counted run started (the command below), rows to
lab/bbr-filter/rows-rate2-1211.jsonl on claude/bbr-rate-sample, pushed as they land.
2026-12-11 20:26 UTC: pushed claude/bbr-rate-sample 1673d111b, feee47343; BBR-RATE-SAMPLE.md's M1 and B1 corrected. Building AR2's server
(/home/user/rs/srv2 at feee47343 with log.patch, CARGO_TARGET_DIR=/home/user/rs/tgt2) and the rig (/home/user/rs, AB and AR at
436801597). `takenFirst250` counts the trace's `taken` changes (a sample equal to the last is not seen). Next: banners and
sha256 into lab/bbr-filter/banners-rate2-1211.json, then the run: `cd /home/user/brs && BIN=/home/user/rs/tgt/release/series-server
BIN_AR2=/home/user/rs/tgt2/release/series-server TREE=/home/user/rs/client DIR=/home/user/rs/demo-series FORMS=LOSS,DEEP18
CELLS=J1,X ARMS=AB,AR,AR2 RUNS=5 OUT=/home/user/brs/lab/bbr-filter/rows-rate2-1211.jsonl NODE_PATH=$(npm root -g) taskset -c 0-2
node lab/bbr-filter/run.mjs` (a resume adds FIRST=<next round>); read by `python3 lab/bbr-filter/verdict.py <rows> --rate2 <banners>`.
2026-12-11 20:24 UTC: the rule below committed before any row. Built in a scratch copy of the patched crate (/home/user/qp): AR2 (`<` in
`end_acks`), 12 tests pass, mutants S1-S3 each fail one new test; the patch regenerated in /home/user/brs (not pushed yet).
The rig building: `R=/home/user/rs A=436801597 bash lab/bbr-filter/build-rig.sh` (AB's and AR's server at 436801597).
Next: push the corrections and AR2 to claude/bbr-rate-sample; build AR2's server at that head
(`git worktree add /home/user/rs/srv2 <head>; git -C /home/user/rs/srv2 apply lab/ranked-deep-cause/log.patch;
CARGO_TARGET_DIR=/home/user/rs/tgt2 cargo build --release -p series-server --features lab-levers,telemetry,lab-classify`);
then the run (command in §The rule).

## The rule (written 2026-12-11 20:24 UTC, before any row)

**Question.** BBR-RATE-SAMPLE-REVIEW's B1: AR (the patch at `claude/bbr-rate-sample` 436801597) drops a send instant's
snapshot at the first ACK frame that samples it, so a later frame acking more packets of that instant makes no sample;
the draft makes one. Does the first-picture and exact-frame cost AR showed (×1.06-1.11, `verdict-rate-1211.txt`) go with
that departure? Checked by intervention: **AR2** = AR with `s.sent_time < p.sent_time` for `<=` in `DeliveryRate::end_acks`
(the instant's snapshot kept until a newer instant is acked), nothing else changed.

**Arms** (Williams order per form and cell, `lab/order.mjs`): **AB** the release (`--congestion bbr`) and **AR**
(`--bbr-delivery-rate`), one server binary built at 436801597 with log.patch and `telemetry,lab-levers,lab-classify`
(`build-rig.sh`); **AR2** (`--bbr-delivery-rate`) from a second binary built the same way at the branch's commit that
carries the `<` patch, run by `BIN_AR2`. The rest of the binaries is the same source. No AA arm (the brief's three
arms): the rule's `|AA/AB − 1|` floor term is left out here and named. **Forms** LOSS, DEEP18; **cells** J1, X;
**5 rounds**: 60 visits. Fixture `dbts_b1-q8-g8` with its exact series `dbts_b1`. Servers and browser on CPUs 0-2, the
relay on 3, as BBR-RATE-SAMPLE.

**Firm differences, checked before any verdict** (a run that breaks one is void): banners `congestion=bbr` for AB without
`bbr_delivery_rate`, with it for AR and AR2; AR2's binary's sha256 differs from AB's and AR's, and its source commit
carries `<` (both recorded beside the banners); AR's and AR2's traces have `taken` rows in every visit; under AR2, no
taken sample above 3× the link in any visit (BBR-RATE-SAMPLE's derived bound: the interval is still at least the min RTT).

**Readings.** Per test arm (AR, AR2) against AB, per form and cell: `firstShown` (both cells), `fillMs` (both),
`jumpMs` (J1), `exactMs` (X): the ratio of medians of kept visits with a bootstrap 95 % interval; floor = the larger of
30 ms over AB's median and 5 %; **helps** under 1 − floor with the interval's top under 1, **costs** over 1 + floor with
its bottom over 1, else **tie**; under 4 kept visits **provisional**, none **unreadable**; every reading printed. AR2
against AR directly on the six **start readings** (`firstShown` in LOSS J1, LOSS X, DEEP18 J1, DEEP18 X; `exactMs` in
LOSS X, DEEP18 X), the same words with AR as the base. Per arm and form: BBR's estimate over the link at 250, 500 and
1000 ms into the visit's first connection (the trace's series, last change at or before t; median over visits, as
`early-rate-1211.txt`), and the count of taken samples in the first connection's first 250 ms (median). Blown visits
(> 1 MB lost) and median lost and sent bytes reported per arm and form, not ruled (10 visits an arm a form).

**Verdict.** If AR costs on fewer than two of the six start readings in this run, the run did not reproduce the cost and
nothing is said of its cause. Otherwise: **the start cost goes with the departure** if AR2 costs on none of the six;
**the start cost stays** if AR2 costs on every start reading AR costs on; **partly** else, each reading named. AR2 is
**the sample fix worth carrying to the host plan** only if it costs on no reading of this run (two forms and two cells;
JIT, J3 and K not run here: named). Nothing is adopted.

**Predictions (theory, two, written before the rows).** *H-B1* (the review's): under AR2 more taken samples in the first
250 ms than under AR, the estimate at 250 ms at 0.8× the link or more (AR's 0.66× on LOSS and DEEP18), and the first
picture a tie against AB. *H-§9* (`bbr-cost.md` §9's): the estimate at 250 ms within 0.6-0.8× under AR2 as under AR, and
the cost stays. **Expected: H-§9**, because AR's own trace already changes its estimate on nearly every ACK row of the
first flight (`rows-rate-1211.jsonl`, an AR LOSS J1 visit: 11 estimate changes between 85 and 98 ms), so the sends of
that flight are not one shared instant, and a frame skipped by B1 can only lose the delivered bytes of one send instant
(*derived*, one GSO send of 24 segments ≈ 29 kB, ~12 ms at the 2.5 MB/s link) against an interval of a round trip and more.

**Never claimed here**: JIT, J3, K; a real link, a phone, the lab host; one DBT volume; the userspace relay on a 4-vCPU
container; the `telemetry` build; the patch's other named departures (§9).
