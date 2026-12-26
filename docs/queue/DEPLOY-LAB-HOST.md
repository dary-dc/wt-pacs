state: blocked
started: 2026-12-26 20:01 UTC
heartbeat: 2026-12-26 20:02 UTC
by: GAQQ5cx1
outputs: none: blocked before any host job; candidate claude/release-next 1a5f52324 checked

## Resume

2026-12-26 20:01 UTC: claimed. Next: the brief.

## Result

**Blocked: the rehearsal needs root on the lab host, and the lab host's jobs do not grant it.** Nothing was run on the host; HOST-LOCK was not taken; the host stays at `f893d7743` as PHONE-SITTING-B1 left it.
1. The first check passed: `claude/release-next` `1a5f523243b4f87f1013ac2853f1e0a3dcb445a9` holds `f85ee6319` and `50aacdd88` (*read from git*).
2. The refused action: plan (1), (2), (3) and (5) type `deploy/BY-HAND.md` "as root in one shell (`sudo -i`)" (its §0): a host nginx installed and configured, files under `/etc` and `/srv`, a container started outside compose, and plan (4) reboots the host. The lab host has no nginx of its own (`docs/design/lab-host.md` set-up installs none; the page and WebSocket come from the `wt-pacs-web` container by `lab/host/deploy.sh`). A job runs `lab/host/<name>.sh` as `labrun` (§2), whose only `sudo` is the egress-profile helper. The only other way is a privileged container through the docker group, which escapes the runner's limits. This session would not do that, nor reboot the host, without the owner's word.
3. Not started, so still owed: the update from `f893d7743` and its way back, seconds without the page, net-check, the restart and the reboot, memory and CPU, from nothing, `page.md`. The line on nginx's old `visits.log` and its folder is still owed to `deploy/BY-HAND.md` (DEPLOY-BY-HAND-PROOF's branch).
4. No fault of the product's or of the page's was found: none was tested. No fix row was appended.
Fixtures and limits: none; no measurement.
**For the owner, in plain words.** This row was meant to rehearse your by-hand update on the lab host: install nginx there, switch it to the new build and back, and reboot it. Each of those steps needs administrator rights on the host. The lab host deliberately gives automated jobs almost no such rights. The only way around that is a container trick that would bypass the limit you set, so I did not try it. To unblock, pick one: (a) give the job user a narrow, named way to run the page's blocks as root and to reboot, then re-run this row; (b) type the page's steps on the lab host yourself; or (c) let the GitHub-runner proof (DEPLOY-BY-HAND-PROOF) stand in, with DEPLOY-READY marked provisional on the lab-host part.
