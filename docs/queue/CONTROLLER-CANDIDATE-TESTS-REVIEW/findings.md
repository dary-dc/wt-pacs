# CONTROLLER-CANDIDATE-TESTS-REVIEW: findings

Reviewed 2026-12-26 by a session that wrote none of the work: `claude/controller-candidate-tests` at `e526f0f5a` (PR 973,
draft into `claude/release-v0`), against its brief (`docs/queue-measure-2026-12-22.md` §CONTROLLER-CANDIDATE-TESTS) and
§Reviews. No blocker. Verdict upheld: **K3 is missed** (the 1 % cell alone decides it). K3 does not hold, so no K4 row is owed.

## What was checked, and how

1. **The predictions are K3's own words.** `docs/queue/CONTROLLER-DECISION/page.md` §6 K3, quoted: *"under iid ≤ 1 % its
   fill ≤ 1.5 × the line rate's time; behind the policer loss ≤ 3 % (Cubic's 0.23 % beside it); on K1's links its jump
   wait ≤ `cubic-restart`'s + 10 %. Refuted by: any of the three missed. An arm that loses is checked once for losing to
   its build."* The protocol (`controller-tests.md` §K3, at `3f1f12c1b`) copies all three and the build check. Its one
   reading, "the line rate" judged as K0's fill on this host because no arm passes ~41 Mbit/s here, is stated in the
   protocol itself, before the run, with the as-written ratio still printed. P30 is added and labelled as added. Holds.
2. **Pushed before the first counted row.** `3f1f12c1b` committed 06:49:38 UTC; the pilot named at `e611dff58` 06:56:28;
   the stopped first start's rows begin 06:56:36, the counted rows 07:06:16. Holds.
3. **Each verdict recomputed from the rows**, by a script written here, not `summary.py`
   ([`recompute.py`](recompute.py), [`pairs.py`](pairs.py)): 216 rows, none erred or `VOID`, six per link and arm, each arm
   24 times at each position. K1: `Q` 4 629 ms, 3.31 × the median of all 18 K0 visits (1 398 ms; the page's 3.30 uses the
   median of the three arms' medians, 1 404): refuted either way. K01 1.09: holds. P50 `Q` 4.04 % (C 4.10 %): refuted
   by the rule; P30 1.84 %: holds. Jump `Q` ÷ `C` R1 0.988, R2 1.031: hold. Deep buffers 1.00–1.03, after a pause a tie.
   Round-paired ranges [0.28–0.99], [0.48–1.14], [0.98–1.11], [0.99–1.07] as printed. `summary.py` on the rows gives
   `summary-k3-2026-12-26.txt` byte for byte.
4. **The candidate's binary from the reviewed commit.** `75e913092` is the commit CONTROLLER-CANDIDATE-IN-LAB-FIX-REVIEW
   named. Its server differs from this branch's (`C`, `B`: `2c2fc1849`) only in `bounded_classify.rs`, `main.rs`,
   `transport/mod.rs`, `tuning.rs` (merge base `2c2fc1849`), so `Q` is `C`'s server plus the controller. Rebuilt here
   (`cargo build --release -p series-server --features lab-levers`, 1 min 12 s): `--congestion cubic-classify-bound` is
   offered, and its ten tests pass. That the binary run was this build rests on the worker's Resume and its log line (m1).
5. **No claim past the host's ceiling** — holds for the verdicts; two sentences of explanation are not labelled (m2).
6. **Is the losing arm below its best?** The 1 % row of `candidate-on-a-relay.md` at `75e913092` predicts this mode
   (*"under ~50 packets in flight one loss is over 2 %, so the window falls into Cubic's own rate and stays"*); the two
   slow K1 visits (rounds 0 and 4, `Q` ÷ `C` 0.98, 0.99) are that design, not a build fault. No rerun owed.
7. **The row's code.** `summary_test.py` passes; six mutants of `summary.py` (bound 1.5→1.6, 3 %→4 %, 1.10→1.12, `>`→`≥`
   on the fill and the jump, overflow left out of the loss) each fail a test. `run.mjs` adds the two policer links only.
   CI on `e526f0f5a` (run 51916960306): gate (lab), deploy and parts green; gate (product) read in the Result.

## Minors (none blocks; for the gathering row)

* **m1** The rows carry no server commit or binary hash, so the arm's build is attested by the Resume only. A row field
  with each arm's `--version` or the binary's SHA-256 would make §Reviews' build check readable from the rows.
* **m2** Two causes are written as measured under "All (M) unless labelled": *"The miss belongs to Cubic's slow start into
  a 20-packet queue on a fill of a few MB"* and, in the plain words and the Result, that the decision's 0.23 % *"does not
  hold for downloads this short"*. Measured is only that `Q` and `C` lose the same 4 % at P50 on this fixture, whose link
  (50 Mbit/s) is above the host's ~41, where the protocol itself registered that drops come in bursts. Label both theory,
  and scope design.md T1's "loses 4.0 % as Cubic does" to this host. The verdict does not move: K1 alone misses K3.
* **m3** "K0's eighteen visits filled in 1 208–1 537 ms (41–43 Mbit/s)": the rows give 38.4–43.3 Mbit/s.
* **m4** "Protocol pushed at `3f1f12c1b` (06:52)": the commit is 06:49:38 and the ledger beat 06:49:45; the pilot's nine
  rows are named but not kept beside the stopped start's three.
* **n1** (an observation) The two slow K1 visits met fewer random losses (36, 43) than the four fast (51–65); theory, not measured: which
  mode a visit falls into is set by when the first losses meet a small window, not by how many it meets.

ready to merge: claude/controller-candidate-tests, e526f0f5a
