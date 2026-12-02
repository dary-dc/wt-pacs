state: started
started: 2026-12-02 22:46 UTC
heartbeat: 2026-12-02 22:49 UTC
by: hRwGqgde
outputs: findings in PR 474's body (pending)
## Resume

Done so far: findings written (docs/queue/FIT-SWITCH-FIX-REVIEW/findings.md): one blocker B1 (a late level picture
into a full store evicts a whole), shown by race.test.mjs (three cases fail on 18b9189f2). No merge.
Next: the full gate on 18b9189f2 (prerequisites building: client/transport/wasm/build.sh, ingest/tools.sh, dockerd),
then the findings into PR 474's body (gh api PATCH), append FIT-SWITCH-FIX-2 and its -REVIEW rows, state done.
