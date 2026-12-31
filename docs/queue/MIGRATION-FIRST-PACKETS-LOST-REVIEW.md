state: started
started: 2026-12-31 20:15 UTC
heartbeat: 2026-12-31 20:26 UTC
by: 7KvSR2eG
outputs: (none yet)

## Resume

2026-12-31 20:26 UTC: raw rows pushed to docs/queue/MIGRATION-FIRST-PACKETS-LOST-REVIEW/ (rerun, watcher, mutants). Next: findings.md, the fix row and its review appended to docs/queue-migration-2026-12-30.md, ledger done
2026-12-31 20:19 UTC: rerun of the five cases done (lost-keep-alive 1 of 5 FAIL: given_up false); quinn 0.11.19 and RFC quotes checked. Next: lost-keep-alive RUNS=10 x2 for its rate, a 1 ms address watcher (scratch) to tell a sampling miss, then own mutants, findings
2026-12-31 20:16 UTC: claimed; built lab/migration at c3d531cf2e (iproute2 by apt). Next: cd lab/migration && ./run.sh lost-writes lost-padded lost-keep-alive lost-owed-ack writes-slowly, then read §8 against the rows, mutants, findings into docs/queue/MIGRATION-FIRST-PACKETS-LOST-REVIEW/ on the ledger
2026-12-31 20:15 UTC: claimed. Next: the brief.

## Result
