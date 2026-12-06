state: done
started: 2026-12-06 15:22 UTC
heartbeat: 2026-12-06 15:29 UTC
by: BREavs2G
outputs: findings here; SURVIVAL-KIT-REVIEW/ (mutants.py, mutants.txt, dial-probe.js, dial-probe.txt, o60-rerun/rows.jsonl.gz); claude/device-round-mobile 6e3df3bbb (docs/lines/client.md); SURVIVAL-KIT-FIX and its review appended; nothing merged, no PR
## Resume
Done 2026-12-06 15:29 UTC. Nothing to resume. SURVIVAL-KIT-FIX is due (blocker B1); SURVIVAL-DEVICE-RUN waits for its review.
## Result
1. **One blocker (B1)**: the driver never runs a void run again (not owed at t0, trigger never came, wipe failed), which the protocol
   requires; harmless on loopback (20 of 20 owed), costly on the phone. Fix row appended.
2. **The defect reproduced** (*measured*, O 60 s, 1 run, the kit's rig rebuilt here): give-up at 28 241 ms, 1 640 refusals from 28.2 to
   32.5 s, frames 10 to 49 withheld (40 of 50), fill never completed, nothing from the cache: the kit's 28 237-28 252 ms and 40 again.
3. **The 28.2 s explained** (*measured* dial, *derived* split): Chromium ends a dial into a drop blackout at 4.0 s itself
   ("Opening handshake failed"), so `dialMs` never doubles: 3 + 5 x (4 + 1) = 28 s. The README's "a dial that hangs" is wrong (S1).
4. Mutants: 10 of 13 killed, each derived reading the brief names killed at least once; 3 survivors minor (m1).
5. The kit's verdicts and their scope hold otherwise; the V0 must stands.

## Scope

Blind review: this session wrote none of SURVIVAL-KIT or its protocol. Read `claude/device-round-mobile` `5455acf67..3ab18ac78`
whole (`lab/devices/survival.py`, `survival-page.js`, `survival-view.js`, `survival_test.py`, the `release_round.py` split, `levers.js`,
`gate.sh`, the docs and the raw folder's README and `read.txt`) against `docs/phone-rows/survival-device.md` and the client at
`claude/release-2026-12-07` `972b5fe3b` (`client/transport/downloader.js`). Run here: the driver's tests and 13 mutants; a dial probe;
one loopback cell again (O, 60 s). Rig for both: one 4-core cloud container, Chrome for Testing 158.0.8127.88 headless (the same build
as the kit's), loopback, the release's server built here, `g1024` regenerated at `FRAMES=50` and packed (82 006 814 B, the kit's size).

## Blocker

* **B1, a void run is never run again.** `Run.done` counts any row of kind `run`, so a run not owed at t0, one whose trigger never
  came, or one whose wipe failed (`ok` false) is skipped by the next invocation (*shown*: a row with `ok: false, owedAtT0: false`
  leaves no run to go). The protocol says such a run "is void and is run again" (`survival-device.md` line 59-60, the protocol
  review's B1, written for a strong Wi-Fi phone where the 10th frame can be the last owed). On loopback all 20 runs were owed, so the
  rows are untouched; on the phone, where each run costs the owner's time, O could end with void runs only and no rerun. Fix: `done`
  takes only an `ok` row, and, in a cell with a frame-count trigger (O, H1, H2, H3, S), only an owed one; the cells triggered at the
  fill's end (O-press, L-doze, I) are owed nothing by design and must not be voided by it. A test with a void row, and its mutant.
  Appended as SURVIVAL-KIT-FIX and its review; SURVIVAL-DEVICE-RUN waits for them.

## Should-fix

* **S1, the 28.2 s give-up is neither of the protocol's branches; the README's reason for O-10's miss is wrong.** The README reads
  O-10's recovery as "a dial that hangs outlasts a 10 s outage; S1's branch". *Measured here* (`SURVIVAL-KIT-REVIEW/dial-probe.txt`):
  under the relay's drop blackout a WebTransport dial does not hang until `dialMs` (5 s); Chromium ends it itself at **4.0 s**
  [4 005-4 033 ms, 3 dials], "Opening handshake failed", a `WebTransportError`, not the client's `DialTimeoutError`, so `dialMs`
  never doubles. *Derived* from the code (`resume`: five tries, each failure followed by 1 s): 3.0 s of silence + 5 x (4.0 + 1.0) s =
  **28.0 s**, against 28.2 s measured four times. So the split the README calls "not measured" is now derived from a measured dial,
  and on this rig an outage withholds only when it outlasts about 25 s after detection; O-10 recovers because its second dial (from
  about 8 s) is still in flight when the link returns at 10 s. S1's hanging branch (~160 s) does not occur on this browser. To a port
  nothing listens on, the dial fails in 2-27 ms (ICMP unreachable on loopback), the protocol's "fails at once" branch, whose give-up
  is about 3 + 5 x 1 = 8 s (derived): what a phone with no network is predicted to do, untested. Correct the README's read in place.
* **S2, `noticed` in O is the give-up, not the detection.** No resume succeeds and nothing is refused until the give-up, so
  `noticed_ms` reads 28 252 for an outage the downloader detected at 3 s. The README says so in prose; `read.txt`'s column does not.
  The view's record has no field for the downloader's `lost`; either record it or label the column for O.

## Minor

* m1, three mutants survive the tests (`mutants.txt`): `noticed` as the later of resume and refusal (no test has both), the exact
  session's resumes dropped (no test has them; and every loopback row's resumes are the view client's, the `exact` side null even for
  the cells opened exact, so neither tests nor data exercise it), `failedOnce` keeping the withheld (equivalent on the test's data).
* m2, `owed_at` needs a frame in the second before t0, and t0 is taken when a post (each second) shows the 10th arrival, while a
  frame takes about 1.6 s at 8 Mbit/s (derived: 1.64 MB a frame): the rule can void runs on this rig by timing alone. All 20 were
  owed; with B1 fixed a void would be rerun, so it only costs time.
* m3, H3's third cut noticed at 6.6 s rather than the doubling's 12 s is left unexplained by the README, rightly marked so; the
  rule's "fourth past 10 s" verdict rests on 2 of 3 runs.

## Checked and holding

* Mutants: 10 of 13 killed, one at least for each derived reading the brief names (noticed, back, false re-dial, withheld)
  (`mutants.txt`, `mutants.py`). The suite: 14 tests green.
* The derived readings match `survival-device.md` §The record of each run, with the protocol review's B2 fix (a false re-dial is a
  resume in a cell with no cut and no network change in the 10 s before it).
* The record keeps no address: `rr.stripped` with the serial, host, home and the dial's secrets, tested (`a_row_keeps_no_secret`).
* The phone path's actions match the page's commands (`svc`, `input keyevent`, `dumpsys deviceidle`); not run on a phone here.
* The verdicts' scope in the README is stated whole: one browser build, headless, loopback, a synthetic series, drop-mode blackouts.

## The rerun

```bash
# a worktree of claude/release-2026-12-07 972b5fe3b, lab/devices/ and lab/viewer/levers.js copied from claude/device-round-mobile 3ab18ac78
./server/scripts/gen_dev_cert.sh && bash client/transport/ts/build.sh && cargo build --release -p series-server -p pack-series
OUT_ROOT=FX FRAMES=50 lab/scripts/gen_htj2k_fixtures.sh g1024   # *.j2c linked as *.htj2k, then pack-series -> g1024.sbnd
CHROME="/opt/pw-browsers/chromium --headless=new --no-sandbox --enable-unsafe-swiftshader" CHROME_FLAGS=--remote-debugging-port=9222 \
  PROFILE=PROF python3 lab/devices/survival.py loopback OUT --series g1024.sbnd --cells O --runs 1
```

Printed: `O run 1 60 s: owed True, noticed 28241 ms, back None ms, withheld 40, fill NOT completed`. Row: `o60-rerun/rows.jsonl.gz`.
Limits: the kit's own (one headless browser build, loopback, a synthetic 16-bit series opened exact, drop-mode blackouts), one run.

## For the owner, in plain words

I checked the tool another session built for the phone's survival tests, and re-ran its most important cloud test myself. The
problem it found is real. I cut the network for a minute while a series was loading. The viewer gave up after 28 seconds and left
40 of the 50 slices blank for good, the same as before. I also found out why it gives up at 28 seconds. The browser abandons each
connection attempt after 4 seconds by itself. The viewer tries five times with a 1-second pause between tries, after 3 seconds
spent noticing the silence: 3 + 5 × 5 = 28. So the earlier note that "the connection attempts hang" was wrong, and I say so. On a
real phone with no signal, an attempt may fail at once instead, and the viewer would give up after about 8 seconds. That is still
to be tested on the phone. One thing must be fixed before your phone run. When a test run does not count (for example, the series
had already finished loading when the network was cut), the tool should repeat it, as the plan says. It does not repeat it, so you
could spend phone time and get fewer usable runs. That fix is queued with its own review. Limits: one test browser in the cloud, a
made-up image series, one repeat of one test, no phone.
