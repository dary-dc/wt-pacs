state: done
started: 2026-12-11 20:20 UTC
heartbeat: 2026-12-11 20:52 UTC
by: wjXGbiBP
outputs: claude/bbr-rate-sample 1673d111b (departures (4), (5) named in bbr-cost.md §9, the claims scoped to the patch, its cause labelled; m2, m3; run.mjs AR2, trace.mjs takenFirst250, verdict.py --rate2, their tests), feee47343 (AR2: the patch with `<`, three crate tests; mutants-rate2.txt), 781610c5d and d776e18c2 (rows-rate2-1211.jsonl, banners-rate2-1211.json, verdict-rate2-1211.txt), 72beb0d84 (bbr-cost.md §9.1, docs/lines/transport.md); claude/work-ledger docs/queue/BBR-RATE-SAMPLE.md (M1, B1 corrected in place); no PR (none named), nothing merged or adopted
## Resume
2026-12-11 20:52 UTC: done. `scripts/gate.sh --quick` GATE OK (871 s) on 72beb0d84 (skipped, each named by the gate: the DICOM
ingest and its checks, the decoders' rebuild and absence checks, the audit, the fetch's rate test, the namespace test, the native
decode, painter and window, the stacks end to end, Firefox and the cross-codec arm, nginx). Nothing to resume.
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

## Result

1. **Corrected in place, dated** (`claude/bbr-rate-sample` 1673d111b; `BBR-RATE-SAMPLE.md`): B1, departure (4) named in bbr-cost.md
   §9 (the shared snapshot dropped at the first ACK frame), the measured cost scoped to the patch (436801597) in §9, the line doc
   and the status file, its "because" labelled theory and one of two candidates; M1 (JIT J1's jump AR 1.13× C); m2 (AR's blown JIT
   visit void, no over-reading; JIT's 1 MB bar at its floor); m3 (the limits' list closes with (4), (5)); n1 (departure (5)).
2. **m1**: tests for the review's R3 and R7 survivors (a loss's restart; app-limited not offered), each failing on its mutant.
3. **AR2 built** (feee47343): `<` for `<=` in `end_acks`, a test that a later frame of a shared instant samples, failing on `<=`.
4. **Run** (rule committed 20:24 UTC, before the first row 20:30; 60 visits, 0 errors, 2 `VOID`; firm differences held): AR2 made
   69 and 65.5 new samples in the first 250 ms (LOSS, DEEP18) against AR's 28 and 25.5 (**measured**), the mechanism moved.
5. **Verdict by the rule: the start cost stays.** AR2 ties AR on all six start readings (ratios 0.986-1.019) and costs on all six
   against the release (first picture ×1.07-1.09, exact frame ×1.07-1.13; AR on five). Departure (4) does not carry the cost;
   AR2 is not the sample fix to carry. Both keep the estimate at 1.01-1.03× the link at the median visit, none blown (AB 4/10 on LOSS).
   Predictions: H-§9 (expected) held on the cost, its 250 ms band missed on DEEP18 (0.90×); H-B1 held on the samples, failed on time.
6. **Fixtures and limits**: `dbts_b1-q8-g8` with `dbts_b1` (one DBT volume); the userspace relay's LOSS and DEEP18, cells J1 and X
   only (JIT, J3, K not run); 5 rounds, 4-5 kept visits a reading; no AA arm (floor 30 ms or 5 %; the earlier run's AA/AB first
   picture 0.985-1.021 on these cells, derived); two binaries differing in the off-by-default patch; one 4-vCPU container
   (servers and browser on 0-2, relay on 3), headless Chromium, software decode, the `telemetry` build; no host, phone or real link.
7. Owner decision: none. Next candidate (theory, not queued): a start that does not wait on the estimate (§9).

**For the owner, in plain words**: the review found the patch skipped some speed readings: quinn sends packets in bunches with one
timestamp, and when a bunch's acknowledgements came back in several messages, the patch read only the first. I fixed that (one
comparison) and timed it against the release and the old patch on the lossy and the deep-queue links. The fix works as intended,
it now takes about two and a half times as many readings in a connection's first quarter second, but the first picture and the
lossless frame are still 7-13 % (about 0.1 s) slower than the release, exactly as slow as with the old patch. So the skipped
readings were not the reason. The remaining explanation is the original one: the release's wrong, too-high early reading happens
to let a fresh connection send a bigger first burst, and a correct reading, however many it takes, does not. That is still a
theory. Both patches keep the speed reading within a few percent of the real link and stop the data floods; neither is ready to
adopt, and the next thing to try is a start that does not wait for the reading.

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
