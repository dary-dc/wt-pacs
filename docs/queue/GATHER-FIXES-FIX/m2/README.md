# m2: `an_ask_finishes_ahead_of_the_fill_queued_before_it` on the release base and the gather (2026-12-23)

Protocol (GATHER-FIXES-REVIEW m2, as written): failures in 20 runs on each tree, interleaved, one container.
A run is the whole `series-server` unit-test binary (`cargo test -p series-server`'s, debug, default features), as CI's
gate runs it, so the test shares the cores with the others. Each tree built once in its own work tree and target dir.

Fixtures and limits: one cloud container, 4 cores, Linux; debug builds; libtest's default threads; no CI runner. A
container's times are not quoted; only failure counts, between arms interleaved on the same machine.

| run | trees, order | file |
| --- | --- | --- |
| 1 | 524e57ed0 (`base`), 80f87b81d (`tip`): 40 runs, seed 20261222 | `base-tip.rows`, `.order`, `run.sh` |
| 2 | base; 01d713a9f (#629 merged, the first change to `server/` after base); b3308eb9f (every server merge but #673); 89b53000d (the gather before this row's merges); tip 80f87b81d: 100 runs, seed 20261223 | `bisect.rows`, `.order`, `run2.sh` |

Results (measured): failures of the test

| tree | run 1 | run 2 | both |
| --- | --- | --- | --- |
| 524e57ed0 | 1/20 | 0/20 | 1/40 |
| 01d713a9f (#629) | — | 5/20 | 5/20 |
| b3308eb9f | — | 4/20 | 4/20 |
| 89b53000d | — | 5/20 | 5/20 |
| 80f87b81d | 5/20 | 6/20 | 11/40 |

b3308eb9f and 89b53000d have the same `server/`, `Cargo.toml` and `Cargo.lock`: their 4 and 5 are one rate's noise.
Derived (one-sided Fisher exact): base 1/40 against the tip 11/40, p 0.002; base's 0/20 against #629's 5/20 in run 2,
p 0.024; base 1/40 against every tree from #629 on, 20/80, p 0.001.

Verdict, scope as above: worse on the gather; the rise comes with the merge of #629 (`claude/goodbye-ends-fill`
`8e83df669`, merged at 01d713a9f) and no later merge adds to it. Why is not established. Theory, not tested: #629 adds
two multi-thread wire tests (one serves 200 frames) that run beside this one and take the cores its two 300 ms sleeps
time against; or #629's goodbye path changes what the server does. Other failures seen: `a_goodbye_right_after_the_asks_still_gets_every_frame`
(#629's rewritten test) twice in the 100 runs of trees with #629, both on the tip (`failure-run7.txt`, `failure-bisect*.txt`), none on base.
Fix row: FLAKY-CHECKS-FIX in `docs/queue-measure-2026-12-22.md`.
