state: done
started: 2026-12-12 07:45 UTC
heartbeat: 2026-12-12 07:47 UTC
by: 92n2GRmh
outputs: claude/bbr-host-three 182cd046c (docs/transport/bbr-cost.md §BBR-HOST-THREE: five dated correction lines and the open-session table; docs/lines/transport.md: a dated correction line); docs/queue/BBR-HOST-THREE.md on claude/work-ledger (Result items 4 and 6 and the plain words, dated correction lines). Nothing run against the host; no PR (none named); nothing merged.

## Resume

2026-12-12 07:47 UTC: **done.** Nothing to resume. Next: BBR-HOST-THREE-FIX-REVIEW (a session that wrote none of BBR-HOST-THREE, its review or this fix).
2026-12-12 07:45 UTC: claimed.

## Result

1. **B1 closed**: option 10's time under random loss now stated as the rule found it, in bbr-cost.md §BBR-HOST-THREE's Verdict and plain words, BBR-HOST-THREE.md Result item 6 and plain words, and transport.md's line: worse on `loss1-40` FT 1.32 [1.07-1.56] and `burst1-40` J1 1.36 [1.01-1.54]; no verdict in six (five noisy: `loss1-40` J1 0.87, J3 0.56, F 0.93, `burst1-40` J3 0.82, FT 1.26; `burst1-40` F 1.16 [0.94-1.22] not decided); no cell a tie. Each a correction line after the old text, which is kept, as the brief's "dated correction line, the old text kept" asks.
2. **B2 closed**: under the wire table, a correction naming the header's scope (sessions with a closing row) and a table per profile and arm of the sessions without one and blown as a range, copied from `docs/queue/BBR-HOST-THREE-REVIEW/unclosed.txt` (`2fd5d6294`); sums checked: 42, 25, 34, 32, 14 open, 147 in all. "AR blown fewer than B" on `burst1-40` now **not read** (AR 18-28 of 31, B 18-22 of 28); "15 of 18" and "0 of 37"/"29 of 38" scoped to closed sessions in the Verdict, predictions and Result item 4; with all sessions (**derived** by summing the review's ranges) random loss B 42-48 of 57, C 0-14 of 51.
3. **m1**: the fairness window named (visit start to end, 2.6-3.7 s before the fill on `clean-40`) with the review's contention-only figures labelled derived. **m2**: the calm-visits prediction said to be read against all of B's visits (0.93 noisy). **n1**: the wire claims' "visits" called sessions in the correction lines.
4. **Also**: two backticked paths to the review got its commit `2fd5d6294` beside them (one in my correction, one in the review's line in transport.md) so `scripts/check_links.py` passes (0 unresolved; the review's line had failed it). Nothing else changed.
5. **Gate**: `check_links.py` passes; the rest of `scripts/gate.sh` not run (docs only, no code touched).
6. **Fixtures and limits**: as BBR-HOST-THREE's: `dbts_b1-q8-g8` only; the lab host (~53 Mbit/s, 2 CPUs; each profile the bound); one GitHub-hosted runner a profile, 4 vCPU, headless Chromium, software decode; n 1-8 per arm and cell; no A/A (10 % guard set, not measured); `deep-18` void; no phone. This row re-read the review's files only.
7. **Owner**: nothing to decide.

**For the owner, in plain words.** The write-up of the lab-host transport test said the modified Cubic loaded the volume about as fast as the release's BBR on lossy links. The rule we fixed before the test does not say that: it found the modified Cubic slower in two of eight timings and could not call the other six. The write-up also counted only the transfers that closed normally; I added the ones cut off between test slots. The big picture holds (BBR wastes far more data than the modified Cubic on lossy links), but whether yesterday's BBR patch wastes more than the release on bursty loss can no longer be told. Only words and one table changed; the old text stays beside each correction.
