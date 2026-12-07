state: done
started: 2026-12-07 17:16 UTC
heartbeat: 2026-12-07 17:24 UTC
by: PTCJqD6c
outputs: findings in this file; claude/hardware-table 0d0ee45e2 (docs/lines/codecs.md: the review and the owed fix); the review's checks in docs/queue/HW-ENERGY-PROTOCOL-REVIEW/ (sweep_combined.py and its rows, sampler_latency.py and its rows); HW-ENERGY-PROTOCOL-FIX and -FIX-REVIEW appended to docs/queue-2026-12-05.md
## Result

Reviewed `claude/hardware-table` at `bff4f67a0`: `docs/decode/hardware.md` §24, `docs/decode/hardware-energy/`,
`lab/devices/energy.py`, `energy_test.py`, `energy_sweep.sh`, `energy-arms-dbt.json`. **Two blockers (B1, B2), both in
the reader, none in the theory.** The verdict (a cell, DBT runnable now) is supported once they are fixed.

**Sources, at their pages (2026-12-07 17:4x UTC).** Every quote of §24.1 found verbatim: `BatteryManager` (five), AOSP
*Measure device power* (seven, the MAX17050 lines included), *Measure power values*, Battery Historian's "Disconnect your
device...", adb's wireless line, Perfetto's charger, Pixel and ODPM lines, `BatteryService.java` (counter line, `-f`,
`batteryServiceSupportCurrentAdbCommand`, "Force battery unplugged, freezing battery state."), `healthd.h` (60 s default),
`Health.cpp:236-237`, `BatteryMonitor.cpp:713-762`, the kernel ABI's `current_now` and `voltage_now` (line-wrapped there).

**Arithmetic re-derived (D), all holds:** 100 mW at 3.9 V = 25.6 mA, 1.28 mAh a 180 s block; ultrasound software 0.23 MP x
10-21 ms/MP + a < 2 ms = 2.3-6.9 ms, x 32 = 74-221 ms/s, x 0.3-1.5 W = 22-331 mW; hardware 3-122 mW; difference -100 to +327,
midpoints +114; DBT 0.2-0.8 core = 60-1 200 mW, minus <= 25 = 35-1 200; 1 - 2 x 0.5^6 = 96.9 %; 12 x 4 = 48 min, 18 x 4 = 72,
+10 = 2 h 10; 1.2 W x 2.17 h = 2.6 Wh. `energy_test.py` re-run: 14 of 14 ok, the numbers §24.5 quotes.

**B1 (blocker): the reader does not give the registered verdict.** §24.4: "The two readings must give the same verdict, or the
pair reads *undecided: the readings disagree*", and a counter refreshed every 20 s or slower "is not read [...] the current
alone gives the verdict". `energy.py read` prints a verdict per reading and applies neither rule (no combined line; `probe`'s
`updateS` reaches nothing in `read`). A local session handed two "verdicts" can report the one it likes: the rule a
pre-registration exists to fix is left to the hand. Measured on the model (`sweep_combined.py`, 20 seeds a cell, D):
combined as registered, 100 mW resolves in 20 and **17** of 20 (1 %, 3 % load), 50 mW in **7** and 6, against §24.3's per-reading
20/18-19 and 10-11/6-7. **Fix**: `read` prints and writes one registered verdict a pair (both readings; the counter dropped,
said so, when the probe's or the block's own update interval is 20 s or more), a claim each in `energy_test.py`, mutated;
§24.3's table and summary give the combined counts ("18 to 20 seeds" becomes 17 to 20).

**B2 (blocker): on a phone, the 80 % sample floor can void every block.** The sampler waits 1 s *after* each `adb shell` read
(`iter(lambda: stop.wait(1), True)`; `probe` the same), so its period is 1 s plus adb's latency, and `read` voids a block
under 0.8 x 180 = 144 samples: any latency above 0.25 s voids it. The modelled battery's virtual clock has no latency, so no dry
run could see it. Measured on a stub whose adb call sleeps (`sampler_latency.py`, 30 s blocks, floor 24, M on the stub): 0.05 s
gives 28-29 samples, 0.15 s 26, **0.3 s 23 (void), 0.5 s 20 (void)**. adb over Wi-Fi spawning `dumpsys` at 0.3 s is plausible
(T, not measured here). **Fix**: sample on a fixed 1 s grid from the block's clock (wait until the next tick, not 1 s after the
read), the floor stated against that grid; `probe` reports adb's median and highest latency; a claim with a slow stub in
`energy_test.py` that fails on today's sampler.

**Not blocking, for the fix or the doc:**
* N1, the model's current noise. The modelled gauge's per-sample noise is 1.5 mA (the MAX17050's offset spec), but the kernel
  ABI says `current_now` is "an instant, single IBAT current reading [...] not averaged/smoothed": sampled once a second under
  a load that decodes in bursts, its spread is the load's, not the gauge's. With 100 mA a sample (assumed) the combined verdict
  resolves 100 mW in 18 and 12 of 20, 50 mW in 3 of 20 (`sweep-combined.txt`). No seed at any noise called the wrong arm, so
  this costs resolution, not correctness. Worth: the probe also reads 60 s under each DBT arm, and §24.3 names the per-sample
  spread as a limit.
* N2, §24.2's DBT row: `fill3`'s 30.4 slices a second on four cores bounds a slice's CPU at **at most** 4 / 30.4 = 0.13
  core-seconds (x86, cores not shown saturated), not "at least". The assumed 0.1-0.4 s may still hold on a phone's slower
  cores; the band's floor (35 mW) is unchanged.
* N3, `parse_health`: AOSP's `dumpState` prints "current now:" twice, the sysfs read first (`BatteryMonitor.cpp:733`) and the
  cached `props.batteryCurrentMicroamps` second (:750); `re.search` takes the first, the fresh one, as §24.1 says. Right, but by
  order, and a vendor's health HAL need not be AOSP's default: the probe should record the dump's raw text once. Its "voltage" is
  the cached millivolts; `block_power` handles the unit.
* N4, void rule: "a counter that rises" is coded as a rising slope over the block; one upward step inside a falling block is not
  voided. A step up with status *Discharging* is a gauge recalibration; say so or void on it.
* N5, scope: the brief asked a dry run "on recorded samples"; the dry runs are on a modelled battery and a stub, no phone's
  recorded series exists. Stated in §24.5 as such; fine.

**Confounds**: charger (cable out, status each sample), heat (start <= 33 C, Williams, temperatures kept), discharge curve
(80-40 %), screen (fixed brightness, same picture), refresh rate and GPU clocks (named, not separated), adb's own draw (same each
block): complete for a first cell. **Fixtures and limits of this review**: a modelled battery whose noise and load spread are
assumed; a stubbed adb with fixed latencies; no phone; the sources as served on 2026-12-07.

**For the owner, in plain words.** The phone's battery can be read from the laptop without rooting it: a charge counter and an
instantaneous current. The earlier row worked out that a hardware decoder could save the phone anywhere from nothing to over a
watt on DBT, and anything from a loss of 0.1 W to a gain of 0.3 W on an ultrasound cine, and designed a two-hour sitting, on
battery, that tells a difference of about 0.1 W or more. The design is sound and its sources check out. But the program that
reads the battery has two faults to fix before the sitting: it prints two separate verdicts instead of the one rule written in
advance, and it reads the battery a little slower than once a second, so on a slow wireless link it would throw away every
block as having too few readings. Both are small fixes, queued as HW-ENERGY-PROTOCOL-FIX with a review after it.

## Resume
Done. Nothing left for this row; HW-ENERGY-PROTOCOL-FIX is due next (a session other than this one reviews it).
