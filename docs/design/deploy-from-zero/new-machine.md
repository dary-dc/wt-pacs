# The viewer on a new machine, from one page

Part of [`deploy-from-zero.md`](../deploy-from-zero.md) §8, 2026-12-23. **Decides:** whether someone with a new machine
and a name gets the viewer running from one short page, with only what runs left on it, nothing of the product changed
and nothing it does left out. **Protocol:** [`deploy/NEW-MACHINE.md`](../../../deploy/NEW-MACHINE.md), each step a command,
a check and an undo, run from its own blocks by `.github/workflows/new-machine.yml` (the page's §What the proof ran).

## What the page is

A fresh Ubuntu, nothing on it: Docker and certbot from Ubuntu's packages, the ports in ufw when it is on, certbot's
certificate copied for uid 10001 with a deploy hook, the series copied, the io_uring profile, then the two images as they
are, two `docker run` with the environment, mounts, ports and health checks `deploy/compose.yml` and `compose.host.yml`
give them: the server on the host's network, the web image's own nginx publishing TCP 443. No nginx, clone, compose or
compiler on the host. **15 commands** from step 1 to step 7, after the 8 settings and the session block (three functions,
one paste); the update 4 lines, the way back 4, dropping the old 3. The page's table holds what the usual deploy gives
against this page and [`BY-HAND.md`](../../../deploy/BY-HAND.md); two things are left out, each with its reason (the
transport on UDP 443, the optimal-quality pair), and deploys from a session.

## Run (2026-12-23)

**Run 51408384061 at `532783ff5`**; raw rows `claude/work-ledger`,
`docs/queue/BY-HAND-ANY-HOST/run-51408384061/`. On each runner, Docker, containerd, runc and nginx purged and
autoremoved first, the before-snapshot taken (every package and version, files under `/etc/wt-pacs`, `/srv`,
`/etc/letsencrypt`, `/var/lib/docker`, `/var/lib/containerd`, `/etc/docker`; `docker`, `certbot`, `nginx` on the path;
listeners on 80, 443, 4433, 8765; `ufw status verbose`), then install at `d38be878b`, the renewal, the update to
`f893d7743`, a team's and an automated visit report, the way back, two more, the update again, the old ones dropped,
one more, every undo, and the snapshot again.

| runner | ufw | cores | reports | page, renewal, update, way back | from `docker stop` to `web healthy` | machine after undo |
| --- | --- | --- | --- | --- | --- | --- |
| x86-64 | off | `--cpus 2` | 1 | passed; Chromium drew the series over WebTransport and the WebSocket, 3 of 3 frames exact each | 8.6 s, 6.6 s | as found |
| ARM64 | on | `--cpuset-cpus 2,3` | 1 | passed | 6.7 s, 6.6 s | as found |
| x86-64 | on | `--cpus 2` | 0 | passed, `/visit-report` 404 | 8.9 s, 7.1 s | as found |

All *measured*. Docker 29.1.3 and certbot 2.9.0, Ubuntu 24.04's. The page served over HTTP/2; the transport file named
`https://viewer.test:4433/id/…` with an empty `cert_sha256`; the renewed leaf was the one served on 4433 and on 443 after
the hook, which did nothing for another lineage; the team's reports were kept across the update and the way back (3
lines at the end, none of the automated ones). The downtime figures are each rounded up to `healthy`'s next 2 s poll:
the page and the transport are both down for those seconds, against BY-HAND's 4.2 s of the transport alone.

**What the runs corrected.** Run 51405234050: every block passed, but step 6's undo was two blocks, run reversed, so the
reports' volume was removed before its container (one block now). Run 51406126291: after the undo `runc` stayed
installed (`apt-get purge --autoremove docker.io` left it on both platforms), so step 1's undo names `containerd` and
`runc`; the proof's own browser packages had been installed after the before-snapshot (now before).

**Limits.** GitHub's 4-core Ubuntu 24.04 runners, loopback only (`viewer.test` in `/etc/hosts`): no other machine, no
provider firewall, ufw's rules applied but not crossed. **A test authority's certificate stands for certbot's**: the
`certificate` and `certificate-undo` blocks (`certbot certonly --standalone`, `certbot delete`) are not run, nor
`certbot renew --dry-run`; that certbot asks on TCP 80 and renews by its timer is *theory* from its documentation. The
151-byte smoke series and a 3-frame grey series; images of two commits of `claude/release-v0`. Docker's iptables chains
left after the undo are not in the snapshot (the page says they stay until a reboot, *theory*).
