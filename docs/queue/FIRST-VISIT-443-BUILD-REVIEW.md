state: started
started: 2026-12-23 08:52 UTC
heartbeat: 2026-12-23 08:54 UTC
by: pf9yazwZ
outputs: (none yet)

## Plan

Blind review (§Reviews) of PR 727, `claude/first-visit-443` at b53baacb0 against `claude/release-v0` d38be878b, read
against FIRST-VISIT-443-BUILD's brief. Checks, in order: (1) the found fault — `deploy.sh` runs `compose.host.yml`,
so the diff's publish line moves nothing — read from the sources; (2) host-setup.sh's nat rule and its removal, ufw and
iptables paths, rerun in a netns as `docs/transport/evidence/udp-443/run.sh` does; (3) deploy.sh's new checks and the
two test files rerun, the 8 mutants redone plus own ones; (4) the evidence page's quotes found at their sources,
theory/derived/measured labels, the "which takes the port" verdict inside its fixtures; (5) nothing outside the brief
changed, the simpler form looked for (e.g. a publish in compose.yml instead of a nat rule); (6) CI's gate on the
branch read, line-doc size on a scratch merge. Ends "ready to merge: branch, commit" or fix rows + their reviews.

## Resume

2026-12-23 08:54 UTC: 09:10 UTC: read the deploy diff at b53baacb0. Two candidate blockers found (not yet written): B1 WT_PORT=443 makes ?client=ws dial wss://DOMAIN/ (TCP 443, nginx, no /id/ in host mode) since compose.host.yml empties WS_URL (ws-session.ts:27); B2 ufw path: WT_PORT=4433 leaves the live nat rule (ufw-init with MANAGE_BUILTINS=no never flushes nat; iptables-restore -n shown in a netns). Next: evidence page quotes, mutants, CI, findings.md in docs/queue/FIRST-VISIT-443-BUILD-REVIEW/.
2026-12-23 08:52 UTC: claimed. Next: the brief.

## Result
