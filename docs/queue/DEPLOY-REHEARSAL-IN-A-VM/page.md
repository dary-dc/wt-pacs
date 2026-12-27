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

## Results (run 52029909567, 2026-12-27 00:12–00:18 UTC, at `claude/deploy-rehearsal-vm` `724874c50`)

The page above was pushed at ledger `297504184` before this, the first and only counted run. Raw rows:
[`run-52029909567/`](run-52029909567/) (each phase's log with `PS4` times, the scripts as run, the watcher's rows).

**Fixture, measured.** KVM was offered (`/dev/kvm` present on `ubuntu-24.04`). The machine: kernel 6.8.0-155, 3 vCPU,
5.9 GB, nginx 1.24.0, Docker 29.1.3, the image's sha256 checked. ufw active, allowing 22/tcp and 443/tcp.

**Every step held (measured, one run).**

| Phase | What was checked | Result |
|---|---|---|
| old, from its own page `6cd68d1ae` | steps 1 to 9, the certbot hook and a renewal, `ufw allow 4433`; nginx kept the team's report | `kept 0 1`, folder uid 33 `0700` |
| update | §A host set up when nginx kept the reports, then `update`; a report to the server | `check` passed; `kept 1 1`, folder 10001 `0700` |
| reboot after the update | boot id `f525b368…` → `f46d338d…` | nginx, Docker, ufw enabled and active; `wt-pacs-server` at `1a5f52324` up and healthy 3 s after the boot read, no command; `-previous` stayed `Exited (0)`; `check` passed |
| way back | `back`; a report to nginx | `check` passed; `kept 1 2`: nginx wrote `visits.log` again, as the page says |
| reboot after the way back | boot id `f46d338d…` → `36905027…` | the same units back; `wt-pacs-server` at `f893d7743` up and healthy; `check` passed |
| forward again | `update`, `keep`; a report to the server | `check` passed at `1a5f52324`; `kept 2 2` |
| undo everything | every `undo`, last to first, and `ufw delete allow 4433` | the machine equal to as found (56 lines each: files under nginx, `/etc/wt-pacs`, `/srv`, the reports, certbot, ufw; containers, images, sockets, ufw's rules, `nginx -T`) |
| from nothing | steps 1 to 9 and the certbot hook at `1a5f52324` | `check` passed; `kept 0 0` |

**One fill each, after each phase (measured, Chromium on the runner, through the port forwards).** 300 frames of the
gate's grey series, over WebTransport and over the WebSocket, after old, the update's reboot, the way back's reboot,
forward again and from nothing: every frame received, exact and drawn, all ten. Fill times are this runner's, between
phases only: WebTransport 1 325–1 371 ms, WebSocket 363–398 ms; no phase differs from another.

**The firewall (measured).** From nothing, before `ufw allow 4433`: the page 200, TCP 4433 no answer, 80 no answer.
After it: TCP 4433 answers (404 to a plain GET), 80 still none, and both transports fill. UDP 4433 shut before the rule
was **not tested** (no QUIC probe was sent then); it was open after, since WebTransport filled.

**Seconds without the page and the server.** From the runner every 0.2 s (each probe up to 1 s): the page never stopped
answering through update, way back and forward again; each reboot took it away 12.4 s and 11.6 s. The server's swap,
from inside (`docker stop` or `rm -f` to `healthy`, `healthy` polling every 2 s, so rounded up): update 4.3 s, way back
4.2 s, forward 4.2 s. From outside the swap is **not measured**: `f893d7743`'s TCP 4433 gave no HTTP answer at any time
(the watcher's probe reads it as none), so the TCP probe cannot see when the old server stops.

**What was typed that the page does not say.** (1) `ufw allow 4433`, on `f893d7743`'s page and this one: both give it
in prose (§7), not in a block. (2) `ADDR`: the machine's own address, which nginx also answers 443 on, not loopback.
Nothing else: every other command is a block of the two pages as written.

**What of DEPLOY-LAB-HOST's plan this does not cover.** The lab host itself and a public network; the net-check from a
GitHub runner over the internet and two interleaved rounds; a server restart during a visit; memory and CPU at rest and
in a fill beside `f893d7743`'s; seconds without the server measured from outside; other browsers and phones.

**Verdict, with its scope.** Yes: on one Ubuntu 24.04 virtual machine with the distribution's nginx and ufw, the update
from `f893d7743` to `1a5f52324`, the way back and forward again hold across a reboot after each, everything the page
starts comes back by itself, the reports are kept where the page says, and undo leaves the machine as found. No fault
of the page or of the product was found, so no fix row. Limits: one run, one machine, QEMU's user network on loopback,
Chromium only, times between phases of this machine only.

**For the owner, in plain words.** Your lab host could not be rebooted by our jobs, so I built a throwaway virtual
server on GitHub's machines, with its own firewall, and set it up as your 12-23 servers are. Then I followed your
by-hand page: updated it, restarted the whole machine, rolled back, restarted again, updated once more, removed
everything, and installed from scratch. Every step worked: after each restart the viewer came back on its own and
showed every image exactly, over both connection types; visitors' reports stayed where they should; removal left the
machine as it was. Your page's only unwritten command is opening the firewall port, which it mentions in words. Whether
this stands in for the lab host's rehearsal is your call.
