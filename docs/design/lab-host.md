# The lab host: transport measured on a real link

*Design, 2026-12-07; nothing built, nothing deployed.* Its review reads it before any build. Sources were read on
2026-12-07 and are quoted as found; a line marked **theory** is not checked here.

## 1 · What it is

The lab host is a small Linux VM the owner rents: 1 vCPU, 1 GB of memory, one public IPv4 behind one-to-one NAT, no IPv6,
an uplink of about 50 Mbit/s. Its address, its name and its provider are never written in the repository; they live on the
host and, for a client that must reach it, in a repository secret. Cloud sessions reach the internet only through an
HTTP(S) proxy, so they can neither SSH to the host nor send it UDP. So the host **pulls** its work and pushes results back,
and opens no new inbound port for control.

```
 cloud session ──push──► lab-host/jobs   (one JSON file a job: commit, script, args, timeout)
                              │
                              │  git fetch every 60 s (HTTPS out, no inbound port)
                              ▼
                     lab host: wt-pacs-lab runner (systemd, user labrun)
                       · checks the job (§2); one at a time (flock); nice 10; timeout
                       · git worktree at the job's commit; runs lab/host/<script> <args>
                       · scrubs the output (§3); commits it
                              │  git push (fine-grained token, this repository only)
                              ▼
 cloud session ◄──fetch── lab-host/results (results/<job>/: status.json, out.txt, files)

 GitHub Actions (GitHub's machines) ──build──► ghcr.io/dary-dc/wt-pacs-{server,web}:<commit>
                                                    │  docker pull (public image, no login)
                                                    ▼
                                         lab host: compose up, the release's deploy
```

Who owns what: the owner owns the host, its setup (§6), the token and the rulesets; the runner (`lab/host/runner.sh`,
installed once by the owner as a copy, not run from the checkout) owns the job's life; each job script under `lab/host/`
owns what it measures; the image workflow owns the images.

## 2 · Jobs

* **Asking.** A cloud session commits `jobs/<id>.json` on the branch `lab-host/jobs`:
  `{"commit": "<40 hex>", "script": "deploy.sh", "args": ["..."], "timeout_s": 900}`. `<id>` is `YYYYMMDD-HHMM-<word>`, unique.
* **What may run.** Only `lab/host/<name>.sh` *as it is at the job's commit*, `<name>` matching `[a-z0-9-]+`; each argument
  matching `[A-Za-z0-9._:=/-]{0,128}`; `timeout_s` at most 3 600. The commit must be reachable from a branch the runner fetched
  from this repository (`git branch -r --contains <commit>` not empty). That last check matters: GitHub serves a fork's commit
  by its hash from the parent repository's network, so "the commit exists" is not "it was pushed here" (**theory**, the
  fork network sharing objects; the review checks it).
* **Running.** One job at a time (`flock` on `/var/lib/wt-pacs-lab/lock`), oldest unanswered first;
  `timeout --kill-after=30 <timeout_s> nice -n 10 bash lab/host/<name>.sh <args>` in a fresh worktree, as `labrun`, with
  `HOME`, `PATH` and the host's own `/etc/wt-pacs-lab/env` (its address, its name) and nothing else.
* **Answering.** `results/<id>/` on `lab-host/results`: `status.json` (`exit`, `started`, `ended`, `commit`, `script`,
  `timed_out`), `out.txt` (stdout and stderr, last 256 KiB), and what the script wrote to `$RESULTS` (1 MiB at most, text
  only). Never on `main`; the runner pushes nothing else.
* **A crash.** The runner writes `running/<id>` before it starts a job and removes it after. At start, a leftover file is
  answered `{"exit": null, "crashed": true}` and its worktree removed. Containers a job started are left as they are:
  `deploy.sh` means them to stay up; the next deploy replaces them.

## 3 · What a result never holds

The host's public and private addresses, its name, its provider's metadata, keys and tokens. The runner replaces each value
of `/etc/wt-pacs-lab/env` (and `hostname`, `hostname -I`) by `<host>`, `<addr>`, `<name>` in every file it commits, then
refuses to push and answers `{"scrubbed": false}` instead if a second pass still finds one of them, an IPv4 address outside
`127.0.0.0/8`, `10/8`, `172.16/12`, `192.168/16` and the documentation ranges, or `-----BEGIN`. A job script reports
measurements, never configuration files.

## 4 · Trust

The repository is public; anyone may read the jobs branch and the results.

* **Who can make the host run code: whoever can push a branch to this repository.** A job names a script at a commit, so a
  push is code execution on the host, as `labrun`, and `labrun` is in the `docker` group, which is root on the host
  (**theory**, Docker's daemon runs as root). Today that is the owner's account and the owner's cloud sessions.
  A pull request from a fork never runs: the runner fetches `refs/heads/*` only, never `refs/pull/*`, and checks
  reachability (§2).
* **No self-hosted GitHub Actions runner.** GitHub: "self-hosted runners should almost never be used for public
  repositories on GitHub" because "any user can open pull requests against the repository and compromise the environment"
  (docs.github.com, *Security hardening for GitHub Actions*). The pull runner above takes no workflow from anyone.
* **The credential**: a fine-grained personal access token, repository `wt-pacs` alone, **Contents: read and write**,
  nothing else, 90 days. "Each token can be further limited to only access specific repositories" and "is granted specific,
  fine-grained permissions" (docs.github.com, *Managing your personal access tokens*). Without the **Workflows**
  permission it cannot change `.github/workflows/`, so it cannot make Actions run code with the repository's secrets
  (**theory**: the third-party reports agree, GitHub's own changelog page was not read here; the review opens it).
* **What someone holding the host can do with it**: push any branch, delete or force-push any unprotected one, write bad
  results. Not: open or merge a pull request (no Pull requests permission), touch settings, secrets or workflows.
  Bounded by two rulesets, the owner's to set (§6):
  1. on `main`, *Require a pull request before merging* ("all changes to the target branch be associated with a pull
     request") and *Block force pushes*, **no bypass**: a token acts as its user, so a bypass for the owner's role is a
     bypass for the token (**theory**; the review checks it against GitHub's docs). Today the repository's ruleset
     *protect main* exists with enforcement **disabled** (read through the API, 2026-12-07). The owner's merges then go
     through the pull request's merge, not a pushed merge commit.
  2. on every branch, *Restrict deletions* and *Block force pushes*, no bypass: a branch can be added to, never lost.
     A merged branch's removal then means switching the rule off for it.
* **The address.** It is never in a commit (§3). A client job that needs it reads the host's own env (on the host) or a
  repository secret (on GitHub's machines, for a client run there).

## 5 · The image and the first jobs

The host cannot build: the deploy images need more than 1 GB (**theory**: the Rust build alone). A workflow,
`.github/workflows/image.yml`, on push to `claude/release-v0` and by hand, runs `docker compose -f deploy/compose.yml build`
on `ubuntu-24.04` and pushes `wt-pacs-server` and `wt-pacs-web` to the repository's container registry, tagged with the
commit, public. **Cost**: nothing. "The use of standard GitHub-hosted runners is free: … In public repositories"
(docs.github.com, *About billing for GitHub Actions*); "GitHub Packages usage is free for public packages" and "Container
image storage and bandwidth for the Container registry is currently free" (*About billing for GitHub Packages*). **Time**:
the same build took 3 min 3 s in the gate's deploy job (one run, 2026-12-06, its cargo cache warm; **measured** by GitHub's
step timestamps).

The first jobs, each a script under `lab/host/`:

* `deploy.sh <commit>`: pull both images at the commit, tag them `wt-pacs-server` and `wt-pacs-web`, and
  `compose up -d --wait` with `deploy/compose.host.yml` and the host's `deploy/.env` (`EVERY_SERIES=1`, the series in
  `STUDIES`); compose builds nothing when the images exist. Reports `docker compose ps` and the image digests.
* `health.sh`: the §The checks from outside rows of `deploy/README.md` that make sense from the host itself (the page,
  the list, a series' transport file), plus `docker inspect`'s health of each server (the `series-probe` handshake, §Health).
  What it cannot see is the port from outside: that is a client off the host.
* `kernel.sh`: reads, changes nothing: `net.ipv4.tcp_congestion_control`, `net.core.rmem_max`, `net.core.wmem_max`,
  `net.core.rmem_default`, `net.core.wmem_default`, `net.ipv4.udp_mem`, the interface's `ethtool -k` GSO and GRO lines,
  `uname -r`, the CPU and memory. The transport's choices this informs are T7 and the UDP buffers of
  [`../transport/design.md`](../transport/design.md).

The series are not in the repository: the owner copies them into `STUDIES` once, as `deploy/README.md` §From an empty host
says; a job that fetches them is left for later. **1 GB** holds two servers and nginx only while the window budget and the
series stay small (**theory**; `kernel.sh` reports memory, `health.sh` the containers').

## 6 · The owner's one-time setup

On the host, as root (every line needs `sudo` from a normal shell). The firewall is iptables, not ufw: "Docker and ufw use
firewall rules in ways that make them incompatible with each other" (docs.docker.com, *Packet filtering and firewalls*).

```bash
apt-get update && apt-get install -y docker.io docker-compose-v2 git iptables-persistent jq
useradd --system --create-home --home-dir /var/lib/wt-pacs-lab --groups docker labrun
install -d -o labrun -m 0700 /etc/wt-pacs-lab
cat > /etc/wt-pacs-lab/env <<'EOF'      # never committed; the scrubber's list (§3)
LAB_PUBLIC_ADDR=<the public IPv4>
LAB_PRIVATE_ADDR=<hostname -I's address>
LAB_NAME=<the DNS name, if any>
EOF
install -m 0600 -o labrun /dev/stdin /etc/wt-pacs-lab/token <<<'<the fine-grained token>'
# host firewall: SSH, the page and the transport in; everything else in dropped
iptables -A INPUT -i lo -j ACCEPT
iptables -A INPUT -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT
iptables -A INPUT -p tcp --dport 22 -j ACCEPT
iptables -A INPUT -p tcp -m multiport --dports 443,4433,4434 -j ACCEPT   # and 80 if certbot answers HTTP-01 here
iptables -A INPUT -p udp -m multiport --dports 4433,4434 -j ACCEPT
iptables -P INPUT DROP
netfilter-persistent save
git clone https://github.com/dary-dc/wt-pacs /opt/wt-pacs-lab/src
install -m 0755 /opt/wt-pacs-lab/src/lab/host/runner.sh /usr/local/bin/wt-pacs-lab-runner   # a copy: updated by hand
install -m 0644 /opt/wt-pacs-lab/src/lab/host/wt-pacs-lab.service /etc/systemd/system/
systemctl daemon-reload && systemctl enable --now wt-pacs-lab
```

The runner's two files come with the build that follows this design's review; until then the block is the shape, not something to paste. Published
container ports bypass `INPUT` ("traffic to and from that container gets diverted before it goes through the ufw firewall
settings"; the same holds for plain `INPUT` rules, **theory**), which is why only the transport, on the host network,
relies on it, and the page's 443 is published on purpose. Rules for published ports go in Docker's chain made for them:
"`DOCKER-USER` … A placeholder for user-defined rules that will be processed before rules in the `DOCKER-FORWARD` and
`DOCKER` chains" (docs.docker.com, *Docker with iptables*).

**At the provider** (in words, no names): allow in TCP 22 from the owner's addresses only, TCP 443 (and 80 for a certificate's HTTP challenge), UDP and TCP 4433
and 4434 from anywhere; nothing else. **On GitHub**: the token (§4), the two rulesets (§4), and the registry packages
made public after the first push.

## 7 · What it removes or replaces

* `deploy/README.md`'s `ufw allow 4433/udp && ufw allow 4433/tcp` line, for this host: the iptables rules above. The README
  keeps it for a host that does not run Docker's published ports beside ufw; the build rewrites the line for both.
* Images built on the owner's machine, or on the host (`compose build`): the workflow's images.
* Nothing in the product changes.

## 8 · Fixtures and limits

The host's uplink, about 50 Mbit/s (the provider's stated cap, measured 44–49 by the owner), bounds every throughput claim
made through it; its one vCPU bounds the server's CPU-heavy cells (a fill's pacing, many sessions). One host, one region,
one provider's network: a measurement through it speaks for that path. Open, for the review: the fork-object check (§2),
token bypass under rulesets (§4), the Workflows permission (§4), and whether 1 GB runs the two servers with the
release's series (§5).
