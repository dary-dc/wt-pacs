state: done
started: 2026-12-27 00:08 UTC
heartbeat: 2026-12-27 00:20 UTC
by: ksjVqtoH
outputs: claude/deploy-rehearsal-vm 724874c50, run 52029909567; docs/queue/DEPLOY-REHEARSAL-IN-A-VM/page.md and run-52029909567/

## Resume

2026-12-27 00:13 UTC: pushed claude/deploy-rehearsal-vm 724874c50 (deploy-rehearsal-vm.yml). Next: read its run: gh api 'repos/dary-dc/wt-pacs/actions/runs?branch=claude/deploy-rehearsal-vm'; fix and rerun; then raw rows to docs/queue/DEPLOY-REHEARSAL-IN-A-VM/, page.md results
2026-12-27 00:10 UTC: page.md pre-registered at ledger 297504184. Next: deploy-rehearsal-vm.yml on claude/deploy-rehearsal-vm (from e341c5da2), push, read the run via gh api actions/runs?branch=claude/deploy-rehearsal-vm
2026-12-27 00:08 UTC: claimed. Next: the brief.

## Result

**Done: the by-hand update from `f893d7743` to `1a5f52324`, its way back and forward again hold on a virtual machine rebooted after each.** Job `deploy-rehearsal-vm.yml` on `claude/deploy-rehearsal-vm` `724874c50`, run 52029909567; page `docs/queue/DEPLOY-REHEARSAL-IN-A-VM/page.md`, pre-registered at ledger `297504184` before the run; raw rows `run-52029909567/`.
1. *Measured*, one run: QEMU/KVM on `ubuntu-24.04` (KVM offered), Ubuntu 24.04 image `release-20261213` pinned by sha256, nginx 1.24.0, Docker 29.1.3, ufw. `f893d7743` set up by its own page `6cd68d1ae` (nginx keeping the reports), then the page's `earlier`, `update`, reboot, `back`, reboot, `update`, `keep`, every `undo`, then steps 1 to 9 from nothing.
2. Each reboot changed the boot id. nginx, Docker, ufw and the server container came back with no command typed, healthy, and `check` passed. The stopped `-previous` container stayed stopped.
3. Reports: `visits.log` kept 1, then 2 after the way back (nginx writes it again, as the page says); the server's day file 1, then 2. Undo left the machine as it was found (56-line snapshot equal).
4. Chromium from the runner filled 300 frames over WebTransport and over the WebSocket after every phase: every frame exact and drawn, all ten fills.
5. Firewall: before `ufw allow 4433`, TCP 4433 and 80 gave no answer; after, 4433 answers and both transports fill. Shut UDP was not tested.
6. The page never went away during update, back or forward; the two reboots took it away 12.4 s and 11.6 s. The server swap took 4.2–4.3 s, timed from inside only: `f893d7743` gives no HTTP answer on TCP 4433, so outside timing is not measured.
7. Typed beyond the blocks: `ufw allow 4433` (the page has it in prose, §7) and `ADDR` (the machine's address). No fault found, so no fix row.
Not covered: the lab host, a public network, the net-check, a restart during a visit, memory and CPU, other browsers. Limits: one run, one VM, loopback port forwards, Chromium only. No PR (the brief names none); the gate was not run (workflow-only branch); release.md is at its 12 288-byte cap, so it was left untouched.
**For the owner:** a throwaway virtual server, set up like your 12-23 servers, went through your by-hand page: update, restart, roll back, restart, update, remove, fresh install. Every step worked and came back by itself after the restarts. Whether this stands in for the lab host is your decision.
