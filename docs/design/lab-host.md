# The lab host: transport measured on a real link

*Design, 2026-12-07; built 2026-12-08 on this branch (`lab/host/`, `.github/workflows/image.yml`), nothing deployed.* Reviewed
the same day (two blockers, the host's credential and a provider leak) and corrected in place the same evening; the build
corrected it again where it settled a detail; the retracted lines are in §9. Sources were read on 2026-12-07 and
are quoted as found; a line marked **theory** is not checked here.

## 1 · What it is

The lab host is a small Linux VM the owner rents: 1 vCPU, 1 GB of memory, one public IPv4 behind one-to-one NAT, no IPv6,
an uplink of about 50 Mbit/s. Its address, its name and its provider are never written in the repository; they live on the
host and, for a client that must reach it, in a repository secret. Cloud sessions reach the internet only through an
HTTP(S) proxy, so they can neither SSH to the host nor send it UDP. So the host **pulls** its work and pushes results back,
and opens no new inbound port for control.

```
 cloud session ──push──► wt-pacs: lab-host/jobs   (one JSON file a job: commit, script, args, timeout)
                              │
                              │  git fetch --prune every 60 s, anonymous (HTTPS out, no inbound port, no credential)
                              ▼
                     lab host: wt-pacs-lab runner (systemd, user labrun)
                       · checks the job (§2); one at a time (flock); nice 10; timeout
                       · git worktree at the job's commit; runs lab/host/<script> <args>
                       · scrubs the output (§3); commits it
                              │  git push (fine-grained token on wt-pacs-lab alone)
                              ▼
 cloud session ◄──fetch── wt-pacs-lab (a second public repository): results/<job>/: status.json, out.txt, files

 GitHub Actions (GitHub's machines) ──build──► ghcr.io/dary-dc/wt-pacs-{server,web}:<commit>
                                                    │  docker pull (public image, no login)
                                                    ▼
                                         lab host: compose up, the release's deploy
```

Who owns what: the owner owns the host, its setup (§6), the token and the results repository; the runner
(`lab/host/runner.py`, run from its own worktree of the host's clone, `/var/lib/wt-pacs-lab/runner`, pinned by the owner at a
commit and moved only by the owner: no job checks it out) owns the job's life; each job
script under `lab/host/` owns what it measures; the image workflow owns the images.

## 2 · Jobs

* **Asking.** A cloud session commits `jobs/<id>.json` on the branch `lab-host/jobs` of wt-pacs:
  `{"commit": "<40 hex>", "script": "deploy.sh", "args": ["..."], "timeout_s": 900}`, those four keys exactly. `<id>` is
  `YYYYMMDD-HHMM-<word>`, `<word>` matching `[a-z0-9-]+`, unique; a file named otherwise is skipped, unanswered.
* **What may run.** Only `lab/host/<name>.sh` *as it is at the job's commit*, `<name>` matching `[a-z0-9-]+`; each argument
  matching `[A-Za-z0-9._:=/-]{0,128}`; `timeout_s` an integer from 1 to 3 600. The commit must be reachable from a branch of this
  repository the runner fetched (`git branch -r --contains <commit>` not empty), and the fetch is `git fetch --prune` so a
  deleted branch's stale ref vouches for nothing. The check is needed: "Commits pushed to any repository in a network can be
  accessible from other repositories in that network, including the upstream repository" (docs.github.com, *About
  permissions and visibility of forks*), so "the commit exists" is not "it was pushed here".
* **Running.** One job at a time (`flock` on `/var/lib/wt-pacs-lab/lock`), oldest unanswered first;
  `timeout --kill-after=30 <timeout_s> nice -n 10 bash lab/host/<name>.sh <args>` in a fresh worktree of the host's clone, as
  `labrun`, with `HOME`, `PATH`, the host's own `/etc/wt-pacs-lab/env` (§6) and `RESULTS` (an empty directory) and nothing else.
* **Answering.** `results/<id>/` on the default branch of `dary-dc/wt-pacs-lab`: `status.json` (`exit`, `started`, `ended`,
  `commit`, `script`, `timed_out`), `out.txt` (stdout and stderr, last 256 KiB), and what the script wrote to `$RESULTS`
  under `files/` (1 MiB at most, text only, symbolic links skipped). A refused job's status is `{"refused": "<why>"}` alone; a
  result §3 withholds keeps its status with `"scrubbed": false, "why": "<the kind found>"`, and nothing else. A job is answered
  when its `results/<id>/` exists. Its commit's author and committer are `lab-host <lab-host@invalid>`, never git's default
  (which would be `labrun@<the host's name>`). The runner writes nothing to wt-pacs.
  A row that uses a result copies the rows it cites into its evidence file in wt-pacs, so the results repository is a
  mailbox, not the record.
* **A crash.** The runner writes `running/<id>` before it starts a job and removes it after. At start, a leftover file is
  answered `{"exit": null, "crashed": true}` and its worktree removed. Containers a job started are left as they are:
  `deploy.sh` means them to stay up; the next deploy replaces them.

## 3 · What a result never holds

The host's public and private addresses, its name, its provider's name, its kernel flavour, keys and tokens. The runner
replaces, in every file it commits and every file's path: the five identifying values of `/etc/wt-pacs-lab/env`
(`LAB_PUBLIC_ADDR`, `LAB_PRIVATE_ADDR` by `<addr>`; `LAB_NAME` and its parent domains down to two labels by `<name>`;
`LAB_PROVIDER`, `LAB_KERNEL_FLAVOUR` by `<provider>`), and what the machine calls itself (its hostname and FQDN, the search
and domain lines of `/etc/resolv.conf`, by `<host>`; each address of `hostname -I` by `<addr>`); an empty value and
`localhost` skipped. A name is matched case-insensitively anywhere, so a short provider spelling also masks words that
contain it (safe, but the owner spells it as the kernel and DMI do); an address is matched whole, so `10.0.0.5` leaves
`10.0.0.50` alone. Then a second pass reads every path and text again and, if it finds one of those values, the token's
value, the prefix `github_pat_`, `-----BEGIN`, or a global IPv4 or IPv6 address (Python's `ipaddress` `is_global`: loopback,
private, link-local `169.254/16`, shared `100.64/10`, `0.0.0.0` and the documentation ranges pass; four-part version strings
and octets over 255 are not addresses), the whole result is withheld: `{"scrubbed": false, "why": ...}`, naming the kind,
never the value. The address forms and `is_global` are `lab/net-client/scrub.py`'s, reused. A job script reports measurements, never
configuration files, never the hypervisor, DMI strings, the CPU's model or an interface's name or driver (on a cloud image
each can name the cloud, **theory**).

## 4 · Trust

The repository is public; anyone may read the jobs branch and the results.

* **Who can make the host run code: whoever can push a branch to wt-pacs.** A job names a script at a commit, so a push is
  code execution on the host, as `labrun`, and `labrun` is in the `docker` group: "The docker group grants root-level
  privileges to the user" (docs.docker.com, *Linux post-installation steps*). Today that is the owner's account and the
  owner's cloud sessions. A pull request from a fork never runs: the runner fetches `refs/heads/*` only, never
  `refs/pull/*`, and checks reachability (§2).
* **No self-hosted GitHub Actions runner.** GitHub: "self-hosted runners should almost never be used for public
  repositories on GitHub, because any user can open pull requests against the repository and compromise the environment"
  (docs.github.com, *Secure use reference*). The pull runner above takes no workflow from anyone.
* **The credential: a fine-grained personal access token on a second public repository, `dary-dc/wt-pacs-lab`, alone**;
  **Contents: read and write**, and Metadata read, which every token carries; 90 days, a choice ("Infinite lifetimes are
allowed but may be blocked by a maximum lifetime policy"). The host reads wt-pacs anonymously (it is public) and holds no
  credential for it, so whoever holds the host cannot write wt-pacs at all. Chosen among three, each for what it can write
  and merge:

  | credential | writes | merges a pull request | cost | verdict |
  | --- | --- | --- | --- | --- |
  | fine-grained token | the repositories chosen for it: "Each token can be further limited to only access specific repositories" (*Managing your personal access tokens*) | yes, where it writes: Contents write carries "`PUT /repos/{owner}/{repo}/pulls/{pull_number}/merge` \| write" and "`POST /repos/{owner}/{repo}/merges` \| write" (*Permissions required for fine-grained personal access tokens*) | pasted once from the browser; renewed every 90 days | **chosen**, on wt-pacs-lab alone |
  | GitHub App, installed on wt-pacs-lab alone | "The installation access tokens can be scoped to single or multiple repositories" | yes: the Apps' table lists the same merge rows under Contents | an app registered, its private key on the host, the runner minting an hour's token from it ("Installation access tokens expire after 1 hour") | the token's reach with more machinery |
  | deploy key (SSH), write | "an SSH key that grants access to a single repository" | yes, by a push to the base branch: "Deploy keys with write access can perform the same actions as an organization member with admin access, or a collaborator on a personal repository" | an SSH key born on the host (nothing pasted, no expiry); GitHub's host key pinned; outbound SSH | as safe on wt-pacs-lab |

  The token is chosen because it has the App's reach with less machinery and is HTTPS like the rest of the runner. The App's
  and the deploy key's quotes were opened by the fix's review (`claude/work-ledger:docs/queue/LAB-HOST-DESIGN-FIX-REVIEW.md`,
  2026-12-08, from GitHub's docs source); the deploy key remains the swap that removes the paste and the renewal.
* **What someone holding the host can do**: anything root can on the host; with the token, push, delete or force-push any
  branch of wt-pacs-lab and merge its pull requests, so a result is trusted only as far as the host is. The token is
  readable by every job (`labrun` owns it, and a second user would not separate them: the docker group is root), which is
  accepted because jobs are code pushed to wt-pacs; the scrubber's second pass looks for it (§3). Not: write wt-pacs, its
  settings, secrets or workflows. Without the **Workflows** permission the token cannot change wt-pacs-lab's workflows
  either (**theory**), and Actions are switched off there (§6), so it cannot run code on GitHub's machines.
* **wt-pacs's rulesets are not needed against the host.** The repository's ruleset *protect main* exists with enforcement
  **disabled** (read through the API, 2026-12-07); whether to turn it on is the owner's choice for other reasons, and this
  design asks nothing of it. The owner keeps merging into `main` as recorded (a pushed merge commit).
* **The address.** It is never in a commit (§3). A client job that needs it reads the host's own env (on the host) or a
  repository secret (on GitHub's machines, for a client run there).

## 5 · The image and the first jobs

The host cannot build: the deploy images need more than 1 GB (**theory**: the Rust build alone). A workflow,
`.github/workflows/image.yml`, on push to `claude/release-v0` and by hand (by hand only once the file is on the default
branch, **theory**: GitHub's rule for `workflow_dispatch`, not opened here), runs on `ubuntu-24.04` what the gate's deploy job
runs before its build, `actions/setup-node` at 22.22.0 and `bash client/decode/wasm/fetch_xxh3.sh` with `COMPOSE_BAKE: "false"`, then
`docker compose -f deploy/compose.yml build`, and pushes `wt-pacs-server` and `wt-pacs-web` to the repository's container
registry, tagged with the commit, public. `packages: write` is granted to that job alone; both workflows today hold
`contents: read`. **Cost**: nothing. "The use of standard GitHub-hosted runners is free: … In public repositories"
(docs.github.com, *About billing for GitHub Actions*); "GitHub Packages usage is free for public packages" and "Container
image storage and bandwidth for the Container registry is currently free" (*About billing for GitHub Packages*). **Time**:
the same build took 3 min 3 s in the gate's deploy job (one run, 2026-12-06, **measured** by GitHub's step timestamps),
cold: the job restores its cargo cache after the build, and Docker's build does not see it. The whole job ran 4 min 20 s
(its check run on `8494f57e6`, read by the review).

The first jobs, each a script under `lab/host/`:

* `deploy.sh <commit>`: pull both images at the commit (a commit the workflow has not built fails, saying so), tag them
  `wt-pacs-server` and `wt-pacs-web`, check the host's clone out at the commit, and from it run
  `docker compose -p wt-pacs -f deploy/compose.yml -f deploy/compose.host.yml up -d --wait --no-build`. Compose reads the
  clone's `deploy/.env` (§6, the README's file, ignored by git), so the deploy's variables live in one fixed place and the
  certificate's renewal hook, linked from the same clone, finds them and the same project (`COMPOSE_PROJECT_NAME=wt-pacs`
  in that file: compose took it from there in the fix's review, `config` from `/` and from the clone). Reports
  `docker compose ps` and the image digests. A commit is the job's argument, so a newer script can deploy an older release.
* `health.sh`: the §The checks from outside rows of `deploy/README.md` that make sense from the host itself (the page,
  the list, a series' transport file), dialled at the host's own address under its name (`curl --resolve`, so no NAT
  hairpin is assumed), plus `docker inspect`'s health of each container (the `series-probe` handshake, §Health) and
  `docker stats`' memory.
  What it cannot see is the port from outside: that is a client off the host.
* `kernel.sh`: reads, changes nothing: `net.ipv4.tcp_congestion_control`, `net.core.rmem_max`, `net.core.wmem_max`,
  `net.core.rmem_default`, `net.core.wmem_default`, `net.ipv4.udp_mem`; the GSO and GRO lines of `ethtool -k` for the
  default route's interface, without its name; the upstream kernel version alone (`uname -r | cut -d- -f1`); `nproc` and
  `MemTotal`. The transport's choices this informs are T7 and the UDP buffers of [`../transport/design.md`](../transport/design.md).

The series are not in the repository: the owner copies them into `STUDIES` once, as `deploy/README.md` §From an empty host
says; a job that fetches them is left for later. **1 GB** holds two servers and nginx only while the window budget and the
series stay small (**theory**; `kernel.sh` reports memory, `health.sh` the containers').

## 6 · The owner's one-time setup

**On GitHub, first.** A public repository `wt-pacs-lab` under the owner's account, with a README so its default branch
exists; in its settings, Actions disabled. A fine-grained token: resource owner the owner, repository access *Only select
repositories*, `wt-pacs-lab`; permission Contents read and write (Metadata read comes with it); 90 days. Nothing changes in wt-pacs. The registry packages
are made public after the image workflow's first push.

**On the host**, a fresh Ubuntu 24.04: the block saved as a file, its first lines filled in, and run as `sudo bash setup.sh`
(pasted into a terminal without bracketed paste, step 4's `read` would take the next pasted line as the token: the fix's
review, m1). The firewall is iptables,
not ufw: "Docker and ufw use firewall rules in ways that make them incompatible with each other" (docs.docker.com, *Packet
filtering and firewalls*). It needs a DNS name whose A record is the host's public address: the WebSocket and Chromium's
QUIC both want a certificate from a public authority (`deploy/README.md` §Why each step). The transport's ports are
4433 and 4434 today; when the transport moves to 443 (`claude/work-ledger:docs/queue/UDP-PORT-REACH.md`, the WebSocket behind nginx first),
the rules follow it.

```bash
set -euo pipefail
# 1. the host's values; none is ever committed
DOMAIN=<the name>; PUBLIC_ADDR=<the public IPv4>; PRIVATE_ADDR=<hostname -I's address, which the server binds>
PROVIDER=<the provider's name, as the kernel and the DMI strings spell it>; EMAIL=<the owner's address, for the authority>
FIRST=<the series the page preloads>; BUILD=<the commit of the build that adds lab/host/>
FLAVOUR=$(uname -r | cut -d- -f3-); [ "$FLAVOUR" = generic ] && FLAVOUR=
export DEBIAN_FRONTEND=noninteractive
apt-get update && apt-get install -y iptables-persistent git certbot python3 ethtool

# 2. the host firewall, saved before Docker exists: Docker writes its own rules at each start, and they are never saved
cat > /etc/iptables/rules.v4 <<'EOF'
*filter
:INPUT DROP [0:0]
:FORWARD ACCEPT [0:0]
:OUTPUT ACCEPT [0:0]
-A INPUT -i lo -j ACCEPT
-A INPUT -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT
-A INPUT -p tcp -m multiport --dports 22,80,443,4433,4434 -j ACCEPT
-A INPUT -p udp -m multiport --dports 4433,4434 -j ACCEPT
COMMIT
EOF
iptables-restore < /etc/iptables/rules.v4        # loaded at each boot before Docker; never `netfilter-persistent save` again

# 3. Docker, and the runner's user (the docker group is root on this host, §4)
apt-get install -y docker.io docker-compose-v2
useradd --system --create-home --home-dir /var/lib/wt-pacs-lab --shell /bin/bash --groups docker labrun
sudo -u labrun git clone https://github.com/dary-dc/wt-pacs /var/lib/wt-pacs-lab/src
sudo -u labrun git -C /var/lib/wt-pacs-lab/src checkout -q --detach "$BUILD"
sudo -u labrun git -C /var/lib/wt-pacs-lab/src worktree add -q --detach /var/lib/wt-pacs-lab/runner "$BUILD"
sudo -u labrun git clone https://github.com/dary-dc/wt-pacs-lab /var/lib/wt-pacs-lab/results

# 4. the token, for wt-pacs-lab alone (§4); typed, not echoed, and kept out of the shell's history
install -d -o labrun -m 0700 /etc/wt-pacs-lab
read -rsp 'token for wt-pacs-lab: ' TOKEN && echo && printf 'https://dary-dc:%s@github.com\n' "$TOKEN" |
  install -m 0600 -o labrun /dev/stdin /etc/wt-pacs-lab/credentials && unset TOKEN
sudo -u labrun git -C /var/lib/wt-pacs-lab/results config credential.helper 'store --file=/etc/wt-pacs-lab/credentials'

# 5. the scrubber's list (§3) and the runner's paths
cat > /etc/wt-pacs-lab/env <<EOF
LAB_PUBLIC_ADDR=$PUBLIC_ADDR
LAB_PRIVATE_ADDR=$PRIVATE_ADDR
LAB_NAME=$DOMAIN
LAB_PROVIDER=$PROVIDER
LAB_KERNEL_FLAVOUR=$FLAVOUR
LAB_SRC=/var/lib/wt-pacs-lab/src
LAB_RESULTS=/var/lib/wt-pacs-lab/results
EOF
chown labrun /etc/wt-pacs-lab/env && chmod 0600 /etc/wt-pacs-lab/env

# 6. the certificate (port 80 is the host's, nothing else listens on it) and the deploy's values, in the clone deploy.sh uses
certbot certonly --standalone -n --agree-tos -m "$EMAIL" -d "$DOMAIN"
TLS=/etc/wt-pacs/tls; STUDIES=/srv/wt-pacs/studies
install -d -m 0755 "$TLS" "$STUDIES"
cp -L /etc/letsencrypt/live/$DOMAIN/fullchain.pem "$TLS/cert.pem"
cp -L /etc/letsencrypt/live/$DOMAIN/privkey.pem "$TLS/key.pem"
chown 10001 "$TLS/key.pem" && chmod 0600 "$TLS/key.pem"
cat > /var/lib/wt-pacs-lab/src/deploy/.env <<EOF
COMPOSE_PROJECT_NAME=wt-pacs
PUBLISH_ADDR=$PRIVATE_ADDR
WT_URL=https://$DOMAIN:4433/
TLS_DIR=$TLS
STUDIES=$STUDIES
SERIES=$FIRST
EVERY_SERIES=1
EOF
chown labrun /var/lib/wt-pacs-lab/src/deploy/.env
ln -s /var/lib/wt-pacs-lab/src/deploy/renew.sh /etc/letsencrypt/renewal-hooks/deploy/wt-pacs
# then copy the series into $STUDIES and `chmod -R a+rX` them (deploy/README.md §From an empty host)

# 7. the runner, from its pinned worktree; updated by hand: git -C …/runner checkout --detach <commit>, then a restart
install -m 0644 /var/lib/wt-pacs-lab/runner/lab/host/wt-pacs-lab.service /etc/systemd/system/
systemctl daemon-reload && systemctl enable --now wt-pacs-lab
```

Each step is **theory** until a fresh host runs it; the runner itself is tested against local repositories (§8). The renewal hook runs as root from a file `labrun`
can write, which gives `labrun` nothing it lacks (the docker group). Published container ports bypass `INPUT` ("traffic to
and from that container gets diverted before it goes through the ufw firewall settings"; the same holds for plain `INPUT`
rules, **theory**), which is why only the transport, on the host network, relies on it, and the page's 443 is published on
purpose. The web container also publishes 8765, which this firewall does not close; with a certificate in `TLS_DIR`, nginx
listens on 8765 inside its container alone, so the published port reaches nothing (`deploy/README.md` §Why each step), and
the provider's firewall closes it besides. Rules for published ports, if one is ever wanted, go in Docker's chain made for
them: "`DOCKER-USER` … A placeholder for user-defined rules that will be processed before rules in the `DOCKER-FORWARD`
and `DOCKER` chains" (docs.docker.com, *Docker with iptables*).

**At the provider** (in words, no names): allow in TCP 22 from the owner's addresses only, TCP 80 and 443, UDP and TCP
4433 and 4434 from anywhere; nothing else.

## 7 · What it removes or replaces

* `deploy/README.md`'s `ufw allow 4433/udp && ufw allow 4433/tcp` line, for this host: the iptables rules above. The README
  keeps it, its line pointing to §Why each step, which now names Docker's warning and these rules as the other way.
* Images built on the owner's machine, or on the host (`compose build`): the workflow's images.
* Nothing in the product changes.

## 8 · Fixtures and limits

The host's uplink, about 50 Mbit/s (the provider's stated cap, measured 44–49 by the owner), bounds every throughput claim
made through it; its one vCPU bounds the server's CPU-heavy cells (a fill's pacing, many sessions). One host, one region,
one provider's network: a measurement through it speaks for that path. The runner is tested by `lab/host/runner_test.py` (in
the gate) against two local git repositories standing for wt-pacs and wt-pacs-lab, stub job scripts and made-up host values,
with every check mutated; nothing has run on a host, under systemd, or against GitHub. Open: whether 1 GB runs the two servers
with the release's series (§5); whether a cloud session reads wt-pacs-lab without its owner attaching it (public, so the
session's git proxy usually serves it; not checked).

## 9 · Corrections (2026-12-07, after the review)

| Retracted | What is true |
| --- | --- |
| "Not: open or merge a pull request (no Pull requests permission)" (§4) | Contents write carries the merge endpoint; a token on wt-pacs could have merged any pull request marked ready. The token now writes wt-pacs-lab alone. |
| The host's credential on wt-pacs, bounded by two rulesets the owner sets (§4) | No credential on wt-pacs; the rulesets are not needed against the host. |
| "Without the Workflows permission it cannot change `.github/workflows/`" of wt-pacs, open for the review (§4) | Moot: the token cannot write wt-pacs at all. |
| `kernel.sh` reports `uname -r` and "the CPU" (§5) | On a cloud image both can name the cloud: the upstream version, `nproc` and `MemTotal` only; the provider's name and the kernel flavour are on the scrubber's list. |
| "its cargo cache warm" (§5) | The build ran cold: the job restores the cache after it, and Docker's build does not see it. |
| The fork-object check, **theory** (§2) | Sourced (*About permissions and visibility of forks*), and the fetch must prune. |
| The setup block of §6, as first written | It could not take a fresh host to a deploy: no name or certificate, no deploy variables in a fresh worktree, a root-owned clone, a package prompt, Docker's rules saved into the boot rules, the token in the shell's history. Each is fixed above. |
| The self-hosted warning cited from *Security hardening for GitHub Actions* | The page moved: *Secure use reference*. |
| The runner `lab/host/runner.sh`, installed as a copy in `/usr/local/bin` (§1, §6; the build, 2026-12-08) | `lab/host/runner.py`, run from a worktree pinned at the owner's commit: the same guarantee (no job moves it) and the scrub's shared module beside it, with no install step. |
| The deploy key "merges a pull request: not by the API" (§4) | It merges by pushing to the base branch, as a collaborator can (the fix's review); moot on wt-pacs-lab. |
| The second pass's IPv4 rule, a list of private and documentation ranges (§3) | `is_global`, which also passes `0.0.0.0`, `169.254/16` and `100.64/10`, and reads no version string as an address (the fix's review, n3). |
| `read -rs TOKEN` in a pasted block (§6) | `read -rsp`, the block run as a file (the fix's review, m1). |
