state: started
started: 2026-12-09 13:46 UTC
heartbeat: 2026-12-09 13:49 UTC
by: ZTKoubbx
outputs: findings in this file; scratch in docs/queue/SINGLE-SERIES-PROBE-REVIEW/
## Resume
2026-12-09 13:46 UTC: claimed (docs/queue-client-2026-12-09.md; the files before it have no due row: 11-30 and 12-05 hold none, 12-09's HOST-OUTAGE-REVIEW waits on HOST-OUTAGE, blocked; SINGLE-SERIES-PROBE done 12:42, inputs unmoved over 20 minutes). Blind review of claude/single-series-probe ff14bb61d. Next: read the six commits; search every user of the root paths (/series/metadata, /wt/dev-transport.json, bare /) in client, deploy, lab, docs; re-run each "nothing broke" claim (gate --quick on the tip, check_equivalence --local).
2026-12-09 13:49 UTC: read the six commits; searched the root paths in client, deploy, lab, scripts, .github, READMEs. Drafted B1: .github/workflows/gate.yml lines 179 and 181 open http://127.0.0.1:8765/ (no ?series=) on the one-series deploy (SERIES=grey), which head.js now refuses; not moved by the probe, not in scripts/gate.sh. Running: wasm build then scripts/gate.sh --quick on ff14bb61d (log /tmp/claude-0/ssr/gate-tip.txt, copied here on end). Next: show B1 with the page on dev-server.py; the README's demo and phone opens (246, 283, 366, 503; deploy/README.md 236); then the result.
