state: done
started: 2026-12-07 18:36 UTC
heartbeat: 2026-12-08 14:49 UTC
by: Dv7xL3y9 (resumed; Pj7V6xtB before the pause)
outputs: findings in this file; claude/hardware-table bc30ac817 (docs/lines/codecs.md: the review cited, N1 and N2 owed)
## Resume
Done. Started by Pj7V6xtB, stopped by the pause with the checks done and the Result unwritten; resumed 2026-12-08 14:49 UTC by Dv7xL3y9,
the branch unchanged at 10c6ac087, the checks re-run once (below) and the Result written. Nothing redone but that re-run.
## Result
**Verdict: no blocker. B1 and B2 are closed against the code; nothing beyond B1, B2, N1-N4 changed.** Reviewed at
`claude/hardware-table` 10c6ac087 (measured, M: this cloud container, no phone; fixtures: energy_test.py's modelled battery and
its stubbed adb at a fixed 0.5 s a call, nothing a phone's number).
* `python3 lab/devices/energy_test.py`: 20 of 20 ok, three runs (12-08). The fix's `mutants.py`: 6 of 6 killed (12-07 and 12-08).
  mutants.py edits energy.py in place: run nothing else on that tree while it runs (a test run beside it on 12-08 read a mutant).
* The six new claims against bff4f67a0's energy.py (the reader before the fix): all six FAIL (12-07), so each claim needs its fix.
* hardware.md diff: §24.3's pair column (17 to 20 of 20 at 100 mW, 7 and 6 at 50 mW, matching the first review's sweep), §24.4
  amended in a dated line, §24.2's "at most" corrected, §24.5 the fix. Nothing else touched.
* **N1** (nit): `on_grid` reads the clock twice, `device.wait(t0 + floor(device.now() - t0) + 1 - device.now())`; a second's edge
  between the two reads makes the wait negative, `time.sleep` raises ValueError and the daemon sampler thread dies silently, so
  the sitting's later blocks read void. Reproduced on a stub clock (12-08: "ValueError: sleep length must be non-negative").
  Two reads 0 to 0.5 us apart here (M), so about 1e-3 a two-hour sitting (D), more if the thread is preempted between them.
  Fix in one line: read the clock once, or `wait(max(0, ...))`. A void block is visible, so no wrong verdict follows; a lost sitting can.
* **N2** (nit): N4's rising-counter rule sets the block's `void`, which also discards its current; a gauge recalibration does not make
  the current wrong. A `counterVoid` would keep the current reading.
Both nits for the next touch of energy.py, before the phone run if one touches it first.

**For the owner, in plain words.** The battery reader for the energy sitting had two faults, and both are now fixed and checked:
it gives one verdict per pair as written in advance, and it keeps reading once a second even when the wireless adb link is slow.
Each fix has a test that fails on the old reader and passes on the new one, and every deliberate break of the fix is caught. Two
small things remain, neither wrong in a result: about once in a thousand two-hour sittings the reader could stop sampling at a
second's edge (the blocks after it would show as void, so you would see it), and a battery-gauge jump throws away the current's
reading along with the counter's. Both are one-line changes for whoever touches the reader next. Nothing for you to decide; the
energy sitting itself still needs the phone, cable out, about 2 h 10 min.
