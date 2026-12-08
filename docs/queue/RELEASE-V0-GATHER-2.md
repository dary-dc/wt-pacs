state: done
started: 2026-12-08 16:54 UTC
heartbeat: 2026-12-08 17:23 UTC
by: GaF5Vv8z
outputs: claude/release-v0 30a70d337 (three --no-ff merges on 77ee2a51e), 4c45b8e42 (docs/lines/release.md); gate log docs/queue/RELEASE-V0-GATHER-2/gate-30a70d337.txt; docs/lines/coordination.md §Decisions this week; PR 509 untouched, nothing in main
## Resume
2026-12-08 16:55 UTC: the three merges made locally, clean (no conflict), on claude/release-v0 77ee2a51e, in this order: claude/net-check
2f0888b20 (an ancestor of lab-host), claude/lab-host 89ec710c3, claude/ws-nginx-443 56d1c5016; each tip is the commit its last
review read plus only that review's line-doc note. Not pushed yet: the whole gate runs on the merged tree first. If this session
ends: redo the three `git merge --no-ff` in a fresh worktree of claude/release-v0 (messages name branch, commit and review), run
`PYTHON=.venv/bin/python scripts/gate.sh` (wasm-pack and cargo-audit to install, dockerd to start, as RELEASE-V0-GATHER did), push.
2026-12-08 17:04 UTC: prerequisites installed (wasm-pack 0.15.0, cargo-audit 0.23.0, meson, venv, vendor, dockerd); the whole gate running on the merged tree.
2026-12-08 17:23 UTC: done. Nothing left to resume.
## Result
1. **Three reviewed branches merged** `--no-ff` into `claude/release-v0` on `77ee2a51e`, no conflict (*measured*): `claude/net-check`
   `2f0888b20` (`354c8f32d`), `claude/lab-host` `89ec710c3` (`e1b1edb3c`; net-check is its ancestor, so merged first),
   `claude/ws-nginx-443` `56d1c5016` (`30a70d337`). Each tip is the commit its last review read plus only that review's line note
   (*read*: LAB-HOST-DEPLOY-KEY-REVIEW read `ff953f53c`, NET-CHECK-BUILD-REVIEW its own fix `1f0cb8aed`, WS-NGINX-443-REVIEW `cbfaecd96`);
   every review of the three lines (design fix, build, deploy key, net check, WebSocket) closed with no blocker.
2. **The whole gate OK at `30a70d337`** (*measured*, 1105 s, 64 steps), the dependency audit run with cargo-audit 0.23.0 and the
   decoders rebuilt in docker to the committed bytes. The new steps ran: the net check's scrub, the lab host's runner. Skipped by name:
   the native painter and window (no lavapipe, Xvfb), the stacks end to end (fixtures not fetched), the viewer's cross-codec arm and
   Firefox, and the web host's nginx check (no nginx here), so the WebSocket through nginx was not re-run by this gather.
3. After it only `docs/lines/release.md` changed (`4c45b8e42`, link check clean). Left for later rows: LAB-HOST-SCRUB-DASHED (the scrub's
   dashed addresses and the deploy-key review's m1), HOST-FIRST-RUN (after VM-SETUP).
4. **Fixtures and limits**: one 4-core cloud container, headless Chromium on SwiftShader, loopback, the gate's own fixtures; nothing
   timed; no host, no phone, no nginx, no Firefox. Nothing reaches `main`; PR 509 is unchanged.

**For the owner, in plain words.** The three transport pieces that were reviewed today and yesterday are now in the V0 branch: the
check that GitHub's machines run against your host, the small program on the host that takes jobs and posts answers back using a
key the host makes itself, and the backup connection moved behind the web server on the usual HTTPS port. They joined without
touching each other's lines, and the full test gate passed on the combined branch, including the security audit of the libraries.
The one thing the gate could not re-check here is the web server itself (no nginx in this machine); its own review tested that part.
Nothing to decide; RELEASE-V0-GATHER-2-REVIEW reads it next.
