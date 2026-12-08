state: started
started: 2026-12-07T23:59Z
heartbeat: 2026-12-08T00:01Z
by: cKwGPJhJ
outputs: findings in this file
## Resume
2026-12-08T00:01Z: diff read (5afa0e764, cbfaecd96 against release-v0 77ee2a51e); no blocker found by reading so far. Next: build the images
from claude/ws-nginx-443 (`docker compose -f deploy/compose.yml build`, dockerd started by hand in the container), then the gate's
deploy step "The WebSocket through nginx on 443, TCP 4433 closed" by hand, both modes' compose config, scripts/gate.sh --quick.
