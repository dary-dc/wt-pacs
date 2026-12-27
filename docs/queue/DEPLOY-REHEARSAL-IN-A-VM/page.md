# The by-hand update rehearsed in a virtual machine that is rebooted

Row DEPLOY-REHEARSAL-IN-A-VM, 2026-12-27. Pre-registered here before the first counted run (§Before the run); the
results are added below it, not above.

## Before the run (written 2026-12-27 00:30 UTC)

**The question.** Does the update by `deploy/BY-HAND.md` (as written at `claude/deploy-by-hand-proof` `e341c5da2`)
from `f893d77432e439190d79b935c7c9e20d022d752a` to `1a5f523243b4f87f1013ac2853f1e0a3dcb445a9`, and its way back,
hold on a machine that is rebooted after each?

**The fixture.** One virtual machine, QEMU with KVM, on GitHub's `ubuntu-24.04` runner: Ubuntu 24.04 server cloud
image `release-20261213`, pinned by sha256 `ce8aacfc…c77e2`; the distribution's nginx 1.24 and Docker; ufw on. Root
inside the machine only. Its network is QEMU's own user-mode network: the runner reaches its 22, 443 and 4433 (TCP and
UDP) by port forwards on loopback, and 80 as a port that must stay shut. No public address. The workflow
`.github/workflows/deploy-rehearsal-vm.yml` on `claude/deploy-rehearsal-vm`, fired by a push to that branch only.

**The sequence.** (a) The machine as found: nginx serving another site, ufw allowing only 22 and 443. (b) `f893d7743`
set up by its own page (`6cd68d1ae`), as a host of 12-23 has it: nginx keeps the visit reports; the firewall opened by
the page's words `ufw allow 4433`. (c) §A host set up when nginx kept the reports, then `update`. (d) Reboot. (e)
`back`. (f) Reboot. (g) `update` again, `keep`. (h) Every `undo`, last to first, and `ufw delete allow 4433`; the
machine compared with (a). (i) From nothing: steps 1 to 9 at `1a5f52324`, the firewall checked shut on 4433 before
`ufw allow 4433` and open after.
After each reboot: the boot id changed; which of nginx, Docker, the server container and ufw came back by themselves;
`healthy`; the page's `check`; one fill of a 300-frame series in Chromium from the runner over WebTransport and one
over the WebSocket, every frame exact. Reports kept counted after each step as by-hand.yml counts them. From the
runner, a watcher polls the page (443) and the server's TCP 4433 every 0.2 s through update, back and forward again.

**Predictions (theory, from the page).** The server container (`--restart unless-stopped`) and nginx, Docker and ufw
(enabled units) come back after each reboot without a command; `wt-pacs-server-previous`, stopped, stays stopped; the
check passes at the commit the link names; every frame exact on both transports; the server is unseen from outside for
about 4 s per container swap and the page for none; nginx's `visits.log` keeps its lines; after (h) the machine is as
in (a). Refuted by any of these failing.

**What each outcome leads to.** All hold: the owner may let this stand in for the lab host's rehearsal (their choice
only); no need of DEPLOY-READY changes. Any fails by the page or the product: its fix row and its review, both named
in DEPLOY-READY's needs.

**Limits, before any result.** A virtual machine, not the lab host; loopback port forwards through QEMU's user-mode
network, not a public network; one run; Chromium only; times only between phases of this one machine.
