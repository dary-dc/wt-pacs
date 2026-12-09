state: started
started: 2026-12-09 13:46 UTC
heartbeat: 2026-12-09 13:46 UTC
by: ZTKoubbx
outputs: findings in this file; scratch in docs/queue/SINGLE-SERIES-PROBE-REVIEW/
## Resume
2026-12-09 13:46 UTC: claimed (docs/queue-client-2026-12-09.md; the files before it have no due row: 11-30 and 12-05 hold none, 12-09's HOST-OUTAGE-REVIEW waits on HOST-OUTAGE, blocked; SINGLE-SERIES-PROBE done 12:42, inputs unmoved over 20 minutes). Blind review of claude/single-series-probe ff14bb61d. Next: read the six commits; search every user of the root paths (/series/metadata, /wt/dev-transport.json, bare /) in client, deploy, lab, docs; re-run each "nothing broke" claim (gate --quick on the tip, check_equivalence --local).
