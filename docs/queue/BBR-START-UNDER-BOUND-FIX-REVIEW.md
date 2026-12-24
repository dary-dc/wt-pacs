state: started
started: 2026-12-24 05:42 UTC
heartbeat: 2026-12-24 05:46 UTC
by: uypU7Sa7
outputs: (none yet)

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
