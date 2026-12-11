state: done
started: 2026-12-11 22:06 UTC
heartbeat: 2026-12-11 22:08 UTC
by: wS33MkPD
outputs: this file; docs/queue/H2-ARM-RUN-FIX-REVIEW/ on claude/work-ledger (floor_compare.py, floor-compare.txt, stock_rederive.py, stock-rederive.txt); claude/h2-arm-build ed4406c12, 3e3cddcd3 (docs/lines/transport.md, one line). Reviewed: claude/h2-arm-build 3ce63fcec, 50e2f6bd3, 7c1e78354 against 571b04ab3; docs/queue/H2-ARM-RUN.md's correction (claude/work-ledger 0dc52f4e0). Nothing changed in the reviewed code, nothing run against the host, no PR (none named).
## Resume
2026-12-11 22:08 UTC: **done**, no blocker. Nothing to resume. H2-ARM-EXT's wait on the fixed reader is over.
2026-12-11 22:06 UTC: claimed.
## Findings

**No blocker. B1, M1, m1 and n1 closed; nothing else changed. One nit.**

**How it was checked.**
1. *The readings rebuilt*: `h2_read.py` at `7c1e78354` run on the job files and rows (`job-A1d,a1d.txt job-A2c,a2c.txt`; `job-A1,a1.txt job-A2c,a2c.txt`; `job-B1,b1.txt job-B2,b2.txt`) gives `read-clean-40.json` byte for byte, and `read-far-40.json` and `read-group-b.json` equal as JSON data. The byte difference is only the order of `held`'s keys: `held()` walks `set().union(...)` of profile names, so its order follows Python's string hash seed (**measured**: two runs, two orders). This is older than the fix (`930f5b5b8` has it).
2. *B1, bbr ÷ cubic*: `floor_compare.py` reads every line of `H2-ARM-RUN-REVIEW/floor-recheck.txt` and checks it against the fixed JSON: 72 per-run readings (median, interval, floor to 6e-4, and verdict) and 15 held verdicts. **87 compared, 0 differ** (`floor-compare.txt`).
3. *B1, S-stock ÷ S*: `floor-recheck.txt` has no S-stock lines, so I re-derived them with my own code (`stock_rederive.py`). It uses numpy's bootstrap (10 000, seed 7), not `h2_read`'s `random`, and computes (S ÷ W of its round) in stock blocks against cubic blocks, with the floor max(2 %, |W's raw stock ÷ cubic interval|). Stock blocks exist only in `clean-40`. Results, mine against `h2_read`'s:
   * K1, A1d: +60.7 % [+52.6, +71.4] floor 0.042, **worse** (h2_read: [+52.5, +71.7] 0.042, worse).
   * K1, A2c: +70.3 %, floor 0.063, **worse** (h2_read: the same).
   * K2 last, A1d: +5.0 % [+0.3, +9.6] floor 0.058, **not decided** (h2_read: [+0.6, +9.6] 0.061).
   * K2 last, A2c: +6.6 % [+1.6, +11.7] floor 0.061, **not decided** (h2_read: [+1.6, +11.8] 0.063).

   So the fix's extra change, `clean-40` K2 last S-stock ÷ S from tie to not decided, follows from the brief's rule, and K1's "S-stock worse" stands.
4. *The new tests, mutated*: `h2_read_test.py` 17 and `h3_read_test.py` pass (30 in all). I ran four mutants:
   * the old floor `m` for both readings: both new tests fail;
   * S-stock floored by S's bbr A/A: the stock test fails;
   * bbr ÷ cubic floored by W's own bbr ÷ cubic: the bbr test fails;
   * the floor from the A/A's upper end only, `max(FLOOR, abs(aa[2]))`: **survives** (n1 below).
5. *M1*: the drop shares come from `h2_read.drop_share` on every `seg-*-qdisc.txt`: A1 `clean-40` 13.69 and `far-40` 0.00; A1d `clean-40` 12.28; A2c `clean-40` 12.09 and `far-40` 0.00; B1 `loss1-40` 1.13 and `loss3-40` 2.35; B2 0.83 and 2.41 (**derived**). These equal the evidence's correction. "Without loss" is now limited to `far-40`, the queue drops are named, and the text says which checks took them is not read (theory, labelled).
6. *m1, n1*: each of the four stale lines has a dated correction under it, with the old text kept:
   * K3 ran in A1d's and A2c's `clean-40`;
   * the four runners;
   * K2's clean stall: S 396-399, H 263-268 ms;
   * the setup-check line names every segment that counts.

   SC5 is now ×0.55 and ×0.34 by §8.1.1's statistic. The new §8.1.1 paragraph is a dated correction and the rule's text is kept. `H2-ARM-RUN.md` has a dated correction under its Result with items 3 and 7 kept. `docs/lines/transport.md` has one line.
7. *Nothing else changed*: `git diff 571b04ab3 7c1e78354` touches only `h2_read.py`, `h2_read_test.py`, the three `read-*.json`, §8.1.1, `evidence/h3-fetch.md` and `docs/lines/transport.md`. `w_ratios.py` and the `read-*-w.txt` files are unchanged. Every within-block reading in the JSON is unchanged (item 1 and the review's re-derivation). The comment budget passes on the branch.

**n1 (nit).** `judged()`'s floor takes max(2 %, |lo|, |hi|) of the A/A interval. No test pins the |lo| term. Both new tests drift the link upward (A/A +0.30, a point interval), so the mutant `max(FLOOR, abs(aa[2]))` passes all 17 tests. It changes no verdict in any of the three readings (**measured**: the mutant re-run on all three, 0 verdicts differ). A test whose A/A drifts downward would pin it. This is not a blocker.

**Note (older than the fix, not in its brief).** `held()`'s key order depends on the hash seed (item 1). A re-read compares as data, not with `cmp`, unless `PYTHONHASHSEED` is fixed. Also, the "S bbr÷cubic (A/A)" entries appear in `held` as "not decided" because they carry no verdict. Both are cosmetic.

## Result

1. **No blocker. B1 closed**: every bbr ÷ cubic verdict, floor and interval in the fixed readings equals `floor-recheck.txt` (87 of 87). S-stock ÷ S, re-derived independently, gives the same verdicts: K1 worse in both runs; K2 last not decided, the fix's one change beyond the review's list. Both new tests fail on the old floor.
2. **M1, m1, n1 closed** as `H2-ARM-RUN-REVIEW.md` states them, each a dated correction with the old text kept. Nothing else changed.
3. **n1 (nit)**: the floor's lower-end term has no test; a downward-drift test would pin it. No real verdict depends on it.
4. **Fixtures and limits** (the run's): `usb_cine` (64 frames, lossy-sourced: a function check), `usb_cine-q8-g8`, `dbts_b1` (K3, `clean-40`). One host of about 53 Mbit/s with two CPUs, every profile under its cap. GitHub-hosted runners (4 vCPU, headless Chromium 141, software decode) on Azure westus, eastus and centralus and AWS us-east-1. netem, not a radio. 5-14 rounds a block. My bootstrap is numpy's, so its intervals agree with `h2_read`'s to within about 0.005. Gate: the lab's Python tests and the comment budget only. The whole gate was not run: the fix touches Python and docs only, no product code.
5. **Owner**: nothing to decide.

**For the owner, in plain words**: I checked the scoring fix for the HTTP/2-against-HTTP/3 race. I re-ran the corrected scoring program on the saved raw data and got the same results it committed. Every BBR-against-CUBIC verdict matches the one the reviewer worked out by hand. For the comparison of the stock HTTP/3 server, which the reviewer had not worked out, I wrote my own separate calculation and it agrees. The new tests catch the old mistake. The text corrections say what the review asked for and nothing more. One small test gap remains, and it changes no result. The conclusions in the last report stand: WebTransport with BBR is clearly faster than with CUBIC on both clean links; HTTP/2 with BBR is a few percent slower on the big download; and "BBR removes HTTP/2's pauses on the long-delay link" is unproven. Nothing needs your decision.
