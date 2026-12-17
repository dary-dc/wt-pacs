state: done
started: 2026-12-17 00:07 UTC
heartbeat: 2026-12-17 00:20 UTC
by: iDffGn3x
outputs: claude/lab-host-v0-check 93927c352 (limits.sh 29df408b2, docs/lines/release.md); claude/net-check 3ca645b8f, d0dc5fa04; lab-host jobs 20261217-0009-v0-deploy, -0011-v0-health, -0013-v0-limits, -0014-v0-limits2; net-check runs 49939597738, 49939982529; no PR, nothing merged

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

1. **Deployed** `claude/release-v0` `a3ac5c27e` (the tip after the last merge; its image and gate runs green 12-16 20:34) on the lab host, `published` mode (`compose.yml` alone), holding the host 00:08 to 00:22 UTC: job `20261217-0009-v0-deploy` exit 0, server and web healthy (*measured*).
2. **`health.sh`** (`-0011-v0-health`) exit 0: COEP, HSTS, the five series, the transport file naming `ws_url` `wss://<name>/id/…` on 443, i.e. through nginx; both containers healthy, 2.5 and 6.5 MiB (*measured*).
3. **Limits** (`lab/host/limits.sh`, new, read-only, on `claude/lab-host-v0-check` `29df408b2`, job `-0014-v0-limits2`): the server container's CPU quota 2 cores (`NanoCpus` 2e9, *measured*); the running server's arguments carry no admission flag, so the build's 256 sessions / 16 an address hold (*derived* from the arguments and `admission.rs`; not measured by dialling).
4. **Net-check from a GitHub runner**, `usb_cine` htj2k, arms `ts` (WebTransport, UDP) and `ws` (WebSocket through nginx), 2 rounds interleaved: run 49939982529, **0 of 4 failed**, 64/64 frames exact and drawn each, fill 2.26 to 2.36 s, first exact frame 1.63 to 1.67 s (*measured*).
5. **A first run failed, not the product**: run 49939597738 (4 of 4 failed, every received frame exact) ran `claude/net-check`'s older page hooks (`lab/viewer/`, `fillMode`) against the V0 page (`decode`). Brought `lab/viewer/` and `client/viewer/check.mjs` to `claude/net-check` as at `a3ac5c27e` (`d0dc5fa04`); the second run is item 4.
6. **Left**: the host at `a3ac5c27e` published, no stats (it was at `621caeaa5` host mode with stats). Gate not run on `claude/lab-host-v0-check` (one shell script added; `bash -n` and the comment budget only); nothing merged, no PR.
7. **Fixtures and limits**: one small host (about 1 GB), one runner's path, headless Chromium with a software renderer, one 16 MiB series, 4 opens; nothing timed beyond the check's own fields, nothing under load, admission not exercised.

**For the owner, in plain words.** The V0 branch as it now stands is running on the lab host in the same shape the release ships, and it works from outside: a browser on a GitHub machine opened a demo series over both the fast path and the WebSocket fallback through the web server, and every frame arrived exact and drawn, four times out of four. The server is held to two cores, and it runs with the new session limits. A first attempt failed only because the lab's check script was older than the page; I updated the check, not the product. No decision is asked of you.
