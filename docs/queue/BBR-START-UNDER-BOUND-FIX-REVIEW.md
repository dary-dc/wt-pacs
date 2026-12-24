state: done
started: 2026-12-24 05:42 UTC
heartbeat: 2026-12-24 05:49 UTC
by: uypU7Sa7
outputs: review only: findings in docs/queue/BBR-START-UNDER-BOUND-FIX-REVIEW/; ready to merge claude/bbr-bound-first-round 5d1453d3a (PR 803), claude/bbr-start-for-release 6cf1d9535 (PR 785)

## Plan

Decides: whether PR 803 (`claude/bbr-bound-first-round`) and PR 785's §8 correction (`claude/bbr-start-for-release`) are ready to merge.
1. Diffs: each branch against its base; nothing outside `loss_bound.rs` (and its test), §8, the design line, the line doc.
2. Code: read the fix against the brief (a round judged only with real flight; `in_flight` where the cap is set; what it removes; no flag) and the BBRv3 draft text quoted on the page.
3. Test: run the new test on the fix and on its parent (must fail there); redo the mutants and add one of my own.
4. Page: rerun the review's `bursts.py` and `recompute.py` on the committed rows; every corrected number in §8 and the design line against their output; correction in place.
5. Gate (or the steps the container can run) on both tips; CI's run on `claude/bbr-start-for-release` read.
6. Line-doc size on scratch merges onto targets. End "ready to merge: branch, commit" or append fix rows.

## Resume

2026-12-24 05:46 UTC: Draft quotes verbatim (date is 2 Nov 2026, not 11-18); bursts.py/recompute.py reproduce every corrected §8 number. Next: gate on both tips (scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/BBR-START-UNDER-BOUND-FIX-REVIEW/gate-*.log), line-doc size on scratch merges, findings.
2026-12-24 05:45 UTC: Tests fail on parent; 4 of 5 mutants caught, e_strict_floor survives (docs/queue/BBR-START-UNDER-BOUND-FIX-REVIEW/mut.txt). Next: draft quote check, bursts.py/recompute.py on run rows vs §8, gate steps.
2026-12-24 05:43 UTC: Plan pushed; diffs read (code: loss_bound.rs + transport-conclusions.md §1 + line doc; page: 6cf1d9535). Next: cargo test loss_bound on 5d1453d3a and on parent with the new tests (git checkout origin/claude/release-v0 -- server/src/transport/loss_bound.rs keeping tests), mutants, then bursts.py/recompute.py on the run rows.
2026-12-24 05:42 UTC: claimed. Next: the brief.

## Result

Done, no blocker. **Ready to merge: `claude/bbr-bound-first-round` 5d1453d3a (PR 803); `claude/bbr-start-for-release` 6cf1d9535 (PR 785).**
Corrections against the rows: `bursts.py` and `recompute.py` rerun on bd9e305a3 give every corrected number in §8 and the design line (bursts of median 11 packets under the bound, 4–5 % one packet; A's bytes +0.026, −0.17 to +0.29, and −0.059, −0.18 to +0.14); each corrected in place.
Code: both new tests fail on release-v0's code and pass on the fix; 4 of 5 mutants caught (`mut.txt`); quinn-proto 0.11.19's call order read and as the page says; the draft's quotes verbatim; nothing outside the brief's files changed.
Gate: `scripts/gate.sh` stops at its prerequisites here (no WASM client); its repo and server steps green on both tips (`steps.log`); no CI run on either commit.
Minors, none a cost to the reader, server or network, so no fix row (for the row that gathers minors): m1 one mutant survives (the floor's size is not pinned from above); m2 the bound's in-flight is the closing batch's, not the draft's `tx_in_flight`, unsaid; m3 the draft's date is 2 Nov 2026; m4 the line doc's T8 pointer leads to no study; m5 both PRs merged put the transport line doc 205 B over its size, each alone fits (785 after a one-line conflict). Details: `docs/queue/BBR-START-UNDER-BOUND-FIX-REVIEW/findings.md`.
Fixtures and limits: one GitHub runner, 40 ms paths, netem's `1000-40-q10` and `300-40-l1`, 20 visits an arm and cell; the fixed bound is not rerun (T1's).
For the owner, in plain words: the loss bound had a bug that let one tiny lost packet at the very start shrink the sending window to almost nothing; the fix waits until a round has carried real data and reads the amount in flight at the right moment, and its tests prove it. The page's corrected numbers all come out the same when recomputed from the raw rows. Nothing about the clock patch changes: it still waits for the controller question (T1).
