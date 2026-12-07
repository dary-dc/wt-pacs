state: done
started: 2026-12-07 16:37 UTC
heartbeat: 2026-12-07 16:59 UTC
by: xeRohkDN
outputs: claude/hardware-table fd0834f50: docs/decode/hardware.md §24 (and its Contents line), docs/decode/hardware-energy/ (sweep, slope-vs-edges, paced dry runs), lab/devices/energy.py, energy_test.py, energy_sweep.sh, energy-idle.html, energy-arms-dbt.json, hwdbt.js paced arm (+ its three claims in hwdbt.test.mjs), docs/lines/codecs.md §In flight. No PR (the row names none).
## Resume
Done. Nothing to resume. Next: HW-ENERGY-PROTOCOL-REVIEW (blind): §24 on claude/hardware-table; re-run python3 lab/devices/energy_test.py, lab/devices/energy_sweep.sh, and node lab/devices/hwdbt.test.mjs --rounds 1 after python3 lab/devices/make_dbt_units.py ingest/.build lab/av1/data/dbts_b1 --slices 12.
## Result
**Verdict: a cell, pre-registered** (§24.4), not "cannot resolve". Sources quoted (S): BatteryManager's charge counter, current
and energy counter definitions; AOSP healthd's dump reads the counter and current fresh from sysfs at each call, `dumpsys
battery` shows a cached copy polled every 60 s by default; the kernel ABI's current_now/voltage_now; batterystats is a model;
Perfetto's rails are mostly Pixel-only; the only gauge AOSP details (Nexus 6) resolves 500 µAh and 156.25 µA. No source gives
the S23's step or update rate, so a 10-min probe measures them. A USB cable charges the phone: the cell runs cable out, adb
over Wi-Fi (every other cell's "on battery" meant the framework's state, not the charge).
**Theory (T, several inputs assumed)**: ultrasound cine, software minus hardware −100 to +327 mW (no sign); DBT at 2 slices/s
+35 to +1 200 mW (hardware cheaper). **On a modelled battery (D)**: 6 rounds of 180 s blocks resolve ≥ 100 mW in 18–20 of 20
seeds, 50 mW about half the time, never the wrong arm; a tie only with ~1 % block-to-block spread.
**Built and dry-run (M, cloud, no phone)**: energy.py (probe, run, read, modelled battery), 12 claims pass, 9 mutants killed;
the DBT paced arm in headless Chromium 158: 12 of 12 decoded, hardware refusal recorded, pace mutant 115/120 late. Cell D runs
now; cell U needs W, S and E arms that loop for a duration (ELEMENT-PLAY-PROBE, SW-ARM-COSTS; PHONE-CARD-COMPLETE writes its arms file).
Phone time ~2 h 10 min, its own sitting. Gate not run whole (lab tools and docs only): comment budget ok, check_links 0 unresolved.
Seen, not mine: hwdbt.test.mjs's G 8 "mutant fixed" latency claim failed at --rounds 1 twice (DBT-HW-G8's claim; 60.6–90.8 ms against 80).

**For the owner, in plain words.** A hardware decoder may not be faster for small ultrasound frames, but it may use less
battery. Android lets a laptop read the battery's charge and current without rooting the phone, but how finely depends on the
phone, and a USB cable charges it, which spoils the reading, so this cell runs with the cable out and adb over Wi-Fi. On paper,
for an ultrasound clip we cannot even say which path uses less; for the DBT view, hardware should clearly use less. A simulated
battery says one sitting of about two hours can tell a difference of a tenth of a watt or more; a smaller one comes back as
"undecided" or "tie", which still tells you the saving is small. The DBT half is ready to run; the ultrasound half waits for
its three player pages to loop for a set time. Nothing for you to decide now.
