state: done
started: 2026-12-25 01:18 UTC
heartbeat: 2026-12-25 02:01 UTC
by: DK7HEjTu
outputs: claude/pace-in-fours-controller 1e267fd75, PR 859

## Resume

2026-12-25 01:59 UTC: results, design line, line doc pushed; draft PR 859. Next: scratch merge onto claude/pace-in-fours + line-doc size step, gate --quick, done.
2026-12-25 01:53 UTC: counted run at round 3 of 4 SCROLL; rows pushed
2026-12-25 01:44 UTC: counted run at round 2 of 4; rows pushed
2026-12-25 01:34 UTC: counted run in progress; rows pushed as they land in lab/want-message/rows/bound.jsonl
2026-12-25 01:24 UTC: 867effb23 protocol pushed; smoke ok (A-bound, not counted). Counted run started ~01:45 UTC: BASE=$PWD DIR=/tmp/wm RUNS=4 ARMS=A,A-bound,A+ CELLS=RETURN,SCROLL LINKS=r150 OUT=lab/want-message/rows/bound.jsonl node lab/want-message/run.mjs (fixture per README). Resume: rerun the rounds missing with FIRST=<k>.
2026-12-25 01:20 UTC: 867effb23: A-bound arm and protocol pushed on claude/pace-in-fours-controller. Next: build (README), smoke 1 visit, then the 24 counted visits per the protocol's command.
2026-12-25 01:18 UTC: claimed. Next: the brief.

## Result

done: r150's fours are bbr's drops (L), not the browser's flow control (F refuted).
Protocol pushed at 867effb23 before the counted rows; 24 visits (A, A-bound, A+; RETURN, SCROLL; r150; 4 rounds by lab/order.mjs), rows at 85ccf93a7.
Gate: A has a four on RETURN in 4 of 4 visits (longest step after, median 973 ms, over the 600 ms reported bound).
A-bound (today's messages, server under --congestion bbr-bound): drops 0.031 of A's, no four in any visit, the reader's frame first in 4 of 4 RETURN visits (frame 15's flight 966-1246 ms against A's 2848-3187); steps 15-30 summed 12.0 s against 13.9 s. SCROLL agrees.
Two VOID visits (relay self-timing) named, neither in the deciding comparison.
Scope: one 4-vCPU cloud container, the trial's relay rig, r150 only, 20 Mbit/s 170-packet tail drop, padded 50-frame fixture, headless Chromium.
Moves docs/transport/design.md §Open (bbr against bbr-bound); docs/lines/transport.md updated; no further row (the default is the owner's; the fix, bbr-bound, already exists).
Gate: scripts/gate.sh stopped at prerequisites (no wasm-pack in this container; not installed by rule); comment budget, line-doc size and node --check run green; CI did not run on PR 859.
Owner: the choice between bbr and bbr-bound stays yours; this adds that bbr makes the reader's asked frame 2-3 s late on r150 and bbr-bound does not.
