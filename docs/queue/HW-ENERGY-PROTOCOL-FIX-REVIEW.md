state: started
started: 2026-12-07 18:36 UTC
heartbeat: 2026-12-08 14:36 UTC
by: Dv7xL3y9 (resumed; Pj7V6xtB before)
outputs: findings in this file
## Resume
Resumed 2026-12-08 14:36 UTC (stalled since the pause): branch unchanged at 10c6ac087; writing the Result.
Stopped on the owner's word mid-review (nothing unpushed; no code changed). Checks done at claude/hardware-table 10c6ac087:
* energy_test.py: 20 of 20 ok. The fix's mutants.py: 6 of 6 killed, none survived.
* The six new claims run against bff4f67a0's energy.py (the old reader): all six FAIL (one verdict, disagree, slow counter,
  counter up, slow adb block 5 samples void, probe 4 samples). So B1 and B2 are closed against the code, each claim failing without its fix.
* hardware.md diff read: §24.3 pair column (17 to 20, 7 and 6 at 50 mW, matching the review's sweep), §24.4 amended in a dated line, §24.2's "at most" corrected, §24.5 the fix. Only B1, B2, N1-N4 touched.
Findings so far, no blocker:
* N1 (not blocking): on_grid reads the clock twice, `device.wait(t0 + floor(device.now() - t0) + 1 - device.now())`; if a second
  boundary falls between the two reads the wait is negative and time.sleep raises ValueError, killing the daemon sampler thread
  silently: the rest of the sitting's blocks read void. Reproduced on a stub clock (ValueError: sleep length must be non-negative).
  Two time.time() reads 0 to 0.5 us apart here (M, container), so about 1e-3 a two-hour sitting (D), more if the thread is
  preempted between them. One-line fix: read now once, or wait(max(0, ...)).
* N2 (not blocking): N4's rising-counter rule sets the block's `void`, which also discards its current reading; a gauge
  recalibration does not make the current wrong. `counterVoid` would keep the current.
Next: write the Result (verdict: no blocker; N1, N2 for the next touch of energy.py), state done, plain-prose paragraph for the owner, push.
