state: done
started: 2026-12-23 15:47 UTC
heartbeat: 2026-12-23 16:09 UTC
by: G6dp94Nj
outputs: claude/host-by-hand d60d39fc6, PR 758

## Resume

2026-12-23 16:05 UTC: Run 51376581219: ARM64 nginx.org and x86-64 no-http2 green end to end (host as found, other site one answer); x86-64 distro failed in setup (nginx restart), fixed 59c23623d. Next: confirm the rerun, open draft PR into claude/deploy-from-zero, line doc release.md (size!), ledger done.
2026-12-23 16:02 UTC: Run 2: steps 0-7 pass on all three (healthy); found: under EVERY_SERIES no read_ring= banner line (page fixed, dd5380f84). Waiting on run 51376127347; next: read it, then server-alone.md §Run by hand, line doc, draft PR.
2026-12-23 15:56 UTC: Pushed 915e3fcba: deploy/BY-HAND.md, .github/workflows/by-hand.yml, README pointer. Next: read the by-hand workflow run (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/host-by-hand), fix, then server-alone.md §Run by hand, line doc, draft PR into claude/deploy-from-zero.
2026-12-23 15:51 UTC: Claimed; writing deploy/BY-HAND.md and .github/workflows/by-hand.yml on claude/host-by-hand (from origin/claude/deploy-from-zero); images used: 2e57ee97 then d38be878 (both platforms, public). Next: push, read the workflow's run.
2026-12-23 15:47 UTC: claimed. Next: the brief.

## Result

Done. `deploy/BY-HAND.md` on `claude/host-by-hand` (d60d39fc6), draft PR 758 into `claude/deploy-from-zero`; `.github/workflows/by-hand.yml` runs the page's own blocks; results in `docs/design/deploy-from-zero/server-alone.md` §Run by hand; raw rows `docs/queue/HOST-BY-HAND-GUIDE/run-51377141928/` here.
Verdict (measured, run 51377141928 at f46849111): the nine steps work but for three, corrected in place. Install, update, way back, update again, drop and every undo passed on x86-64 (Ubuntu nginx 1.24.0; nginx 1.28.0 built without HTTP/2) and ARM64 (nginx.org 1.31.11). The host's other site gave one answer throughout (175 to 203 asks per runner), and the host was left as found.
Found: the template's `http2 on;` is refused by 1.24.0 and by a build without the module; the steps' fallback `listen 443 ssl http2;` turned HTTP/2 on for the host's other site (1.24.0 and 1.31.11). The page uses `http2 on;` only on 1.25.1+ with the module, else `listen 443 ssl;`. A server of every series prints no `read_ring=` line, so the page checks the seccomp profile in `docker inspect`. No fix row: both are fixed in the page; the banner needs no change because the profile check shows what the line would.
Cores (measured): `--cpuset-cpus 2,3` gave the server cores 2-3 and no quota; `--cpus 2` all four cores and a 2-core quota.
Fixtures and limits: GitHub 4-core runners, Docker 28.0.4, the 151-byte smoke series, images of 2e57ee97a and d38be878b, a test CA, one other site, loopback only: no firewall, no other machine, no browser opened the page. A site file sorting before the host's is not run (theory: it would become the default server).
Gate: not run here (the container has no built WASM client: the prerequisite step stops); the gate workflow does not run for this branch or its base. The by-hand workflow is green at 59c23623d and f46849111.
How it serves the value statement: a host owner can run the viewer's server beside their own nginx, by hand, with every step checked and reversible, and nothing else on the host disturbed.
For the owner, in plain words: the by-hand guide works on both kinds of machine. The old notes had one dangerous step: on an older nginx they would have quietly changed how the host's other websites talk to browsers. The guide now avoids that, and a robot re-runs the whole guide, undo included, on every push to its branch.
