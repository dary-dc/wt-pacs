state: started
started: 2026-12-17 00:07 UTC
heartbeat: 2026-12-17 00:18 UTC
by: iDffGn3x
outputs: claude/lab-host-v0-check 29df408b2; claude/net-check 3ca645b8f, d0dc5fa04

## Plan

Decided: the commit is `claude/release-v0` a3ac5c27e (the tip; its image and gate runs green 12-16 20:34). The mode is
`published` (`compose.yml` alone, the release's shape): the WebSocket goes through nginx's 443, which `host` mode bypasses.
Steps, holding the host: (1) `deploy.sh a3ac5c27e… published`; (2) `health.sh`; (3) the limits in force, read by a
read-only `lab/host/limits.sh` on `claude/lab-host-v0-check` (each container's CPU quota from `docker inspect` and the
server's running arguments from `docker top`: no admission flag, so the build's 256/16 defaults hold, *derived*);
(4) a net-check ask on `claude/net-check`: arms `ts` and `ws`, a whole series, the viewer check ("every frame complete,
exact and drawn"); (5) the host left at a3ac5c27e published, the hold freed. Options ruled out: `host` mode (the WS arm
would not cross nginx); measuring admission by 17 dials (no tool for it here; stated as not measured). A failure is named
with its log, not fixed. Check: each job's exit and lines, copied to `docs/queue/LAB-HOST-V0-CHECK/`.

## Resume

2026-12-17 00:18 UTC: net-check run 49939597738 failed 4/4: the check's page hooks on claude/net-check were older than the v0 page (fillMode vs decode), every received frame exact; run 2 asked at d0dc5fa04 with lab/viewer and check.mjs as at a3ac5c27e. Next: read run 2, then free the host
2026-12-17 00:15 UTC: deploy a3ac5c27e published exit 0, health exit 0, limits2 (29df408b2) server nano_cpus 2e9, no admission flag; net-check asked on claude/net-check 3ca645b8f. Next: read its run (gh api actions runs?branch=claude/net-check), then free the host
2026-12-17 00:09 UTC: plan pushed; claude/lab-host-v0-check 3cc07a1f3 (limits.sh). Next: host.py hold, then run deploy.sh a3ac5c27e1716df70284003800563eb688b4cbb5 published --commit a3ac5c27e
2026-12-17 00:07 UTC: claimed. Next: the brief.

## Result
