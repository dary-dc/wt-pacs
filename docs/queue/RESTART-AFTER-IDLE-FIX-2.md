state: done
started: 2027-01-01 03:55 UTC
heartbeat: 2027-01-01 04:54 UTC
by: R6WPuhsL
outputs: claude/restart-after-idle, 795ae3e815, PR 1113 (draft, CI green)

## Resume

2027-01-01 04:47 UTC: Still waiting on CI for 795ae3e815; result drafted; then ledger.py done
2027-01-01 04:37 UTC: PR 1113 body updated; waiting on CI for 795ae3e815 (gh api commits/795ae3e815/check-runs), then done
2027-01-01 04:35 UTC: All pushed (795ae3e815): caps (1) and (2) screened, both overflow; (3) by reading; evidence §6, design line, line doc. Next: PR 1113 body, CI read, gate log, done
2027-01-01 04:31 UTC: Option (2) screened (rows/v5-clean-peak): overflow 2/8 fix vs 4/8 parent, drops from 146 ms: fails. (3) fails on reading RFC 7661 4.4. Next: mutants, gate, evidence §6, line doc, PR 1113 body, done
2027-01-01 04:27 UTC: Option (2) (clean peak held one round, 3f..) screen running, rows in /home/user/m-rows/s2, K0=42 K1=43; next read it, then (3) read from RFC 7661 (it preserves cwnd: no cap)
2027-01-01 04:15 UTC: Option (1) screened, 2 rounds (rows/v4-one-round): overflow 4/8 fix vs 3/8 parent, drops from 103 ms, after the one round lets go. Next: option (2) the largest clean in-flight held one round, screen K0=42 K1=43 C725_ROUNDS=0
2027-01-01 03:59 UTC: B2 and option (1) pushed (6ec0b66615). Next: rig in /home/user/m-par (65bd28db8d) and m-fix (+ this loss_bound.rs), fixtures, 2-round screen, then 12 rounds K0=20 by run.sh
2027-01-01 03:55 UTC: Claimed 03:56. Next: B2 run.sh paths from env, B1 evidence corrected, then option (1) in loss_bound.rs, then the r40/c725 run by run.sh
2027-01-01 03:55 UTC: claimed. Next: the brief.

## Result

Done 2027-01-01: no restart held one round passes; none adopted, PR 1113 (`claude/restart-after-idle` at 795ae3e815) not to merge.
B2: `run.sh` takes PAR, FIX, FX and ROWS from the environment (check_personal_paths green). B1: evidence §4, §5 and owner paragraph corrected in place (overflow 2/80 pooled, not gone); design.md's line too.
(1) the rate's cap, no BBR-window floor, one round (**measured**, r40 FLICK D/DS 0/3 %, rounds 40-41, 8 visits a tree, interleaved against `65bd28db8d`): overflow in 400 ms 4/8 fix vs 3/8 parent; rows/v4-one-round.
(2) the largest clean in-flight, one round (rounds 42-43): overflow 2/8 vs 4/8; fix packets in 400 ms 723-857 (none slow, parent 830-859); first drop 100-225 ms after the restart; rows/v5-clean-peak.
(3) RFC 7661 §4.4 preserves cwnd through a 4 s idle: no cap (**read**).
*Derived:* the round ends ~one min RTT after the restart, then BBR's window (over line + queue) is released: a one-round cap only delays the overflow. The first fix avoided it only by outliving the restart, which is what made it slow.
Code left at (2): growth_linear and the PACER_GAIN/BDP rate term removed; 15 tests; 11 mutants each fail (m2's M9, M10 pinned). Both readers (the branch's and the review's) agree on every count.
Not run: the 12-round check and c725 for caps that failed the 2-round screen (as §3's caps were stopped); the full gate here (no WASM toolchain, not installed); CI green on PR 1113 at 795ae3e815 (run 53089259210).
Fixtures: one relay in a 4-core container, r40 (20 Mbit/s, 20 ms, 170 pkts), dbts_b1 sizes padded, bbr-bound --initial-window-bytes 240000 --shallow-send-buffer, Chromium headless.
For the owner, in plain words: holding the slower restart for just one round trip, as the specification does, does not help. After that round trip the server releases its whole window and the buffer overflows as often as before. Holding it longer keeps the buffer safe but makes the restart slow. The possible gain is small: sometimes a tenth of a second after a pause, and only on the slow test link. I recommend closing PR 1113 unadopted, unless you want a different bound on BBR's window in general (not in this row's options).
