state: started
started: 2026-12-08 17:36 UTC
heartbeat: 2026-12-08 17:38 UTC
by: MfQ8zpfS
outputs: findings in this file
## Resume
2026-12-08 17:36 UTC: claimed. Next: read the brief, V0-FRONT-DOOR-LEAKS's status file and claude/v0-front-door-leaks c42e3c794 against claude/release-v0 77ee2a51e; check every claim at its source.
2026-12-08 17:38 UTC: claims checked at source (origin.rs, server-start.sh, nginx template, admission.rs, websocket.rs; podman-run(1), WICG LNA, Chrome blog, chromestatus, podman-compose 1.6.0). B1 found: admission.md table wrong on claude/release-v0 since WS-NGINX-443 (WebSocket behind nginx is one address). Next: merge claude/release-v0 into claude/v0-front-door-leaks (one trivial conflict, docs/lines/transport.md), correct the table and verdict, check_links + comment_budget, push.
## Result
