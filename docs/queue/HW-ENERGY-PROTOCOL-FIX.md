state: done
started: 2026-12-07 18:10 UTC
heartbeat: 2026-12-07 18:27 UTC
by: oqYsvJQG
outputs: claude/hardware-table 30b77d5ce (six failing claims first), bb3d4a5f0 (lab/devices/energy.py fixed; raw and mutants in docs/decode/hardware-energy/reader-fix-2026-12-07/), 10c6ac087 (docs/decode/hardware.md §24.2-24.5, docs/lines/codecs.md). No PR (the row names none).
## Result
Fixed both blockers of HW-ENERGY-PROTOCOL-REVIEW in the reader, claims first (M, cloud, no phone).
**B1**: `read` now gives one verdict a pair as §24.4 registers it (both readings agree, else *undecided: the readings disagree*),
prints it once and writes it to report.json `verdicts`; the counter's update interval is measured over the run's own samples and at
>= 20 s the counter is dropped, the current alone deciding, said so. §24.3's table gains the pair's column (D, model): 100 mW resolves
in 20 and 17 of 20 seeds (1 %, 3 % load spread), 50 mW in 7 and 6; the summary's "18 to 20" now reads 17 to 20, matching the review.
**B2**: sampler and probe on a fixed 1 s grid (a slow read skips a tick, never shifts it); probe reports adb's median and highest
latency. Stubbed adb at 0.3 and 0.5 s: 30 of 30 samples a 30 s block, none void (old: 23 and 20, void).
**Claims**: six new, all FAIL on the old reader (before-fix.txt), 20 of 20 pass after; six mutants of the fix, each killed.
**N1** answered in §24.3 (the per-sample spread named as a limit with the review's numbers; no probe under load registered).
**N2** taken: §24.2's "at least 0.13 core-seconds" corrected in place to "at most". **N3** taken: probe saves the source's raw
text once. **N4** taken: any upward counter step voids the block (it was the block's slope), a claim and a mutant.
§24.4 amended in a dated line, only where B1, B2 and N4 touch it. Gate not run whole (a lab tool and docs): comment budget ok,
check_links 0 unresolved. Fixtures: a modelled battery (noise assumed), a stubbed adb with fixed latency; nothing is a phone's number.

**For the owner, in plain words.** The program that reads the phone's battery during the energy sitting had two faults. It printed
two verdicts, one from the charge counter and one from the current, and left it to whoever ran it to pick; now it prints the single
verdict written down in advance: both must agree or the answer is "undecided". And it read the battery once a second *plus* however
long the wireless adb call took, so on a slow link every block could have been thrown out for too few readings; now it reads on
the tick of each second whatever the delay, and reports how slow adb was. With the honest single verdict the simulated sitting
still tells a 0.1 W difference apart in 17 to 20 tries of 20. Nothing for you to decide; a separate session reviews this next.
## Resume
Done. Next: HW-ENERGY-PROTOCOL-FIX-REVIEW (another session): python3 lab/devices/energy_test.py; python3 docs/decode/hardware-energy/reader-fix-2026-12-07/mutants.py (both from the repo root of claude/hardware-table at 10c6ac087 or later).
