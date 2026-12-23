# The lab host: transport measured on a real link

*Design, 2026-12-07; built 2026-12-08 on this branch (`lab/host/`, `.github/workflows/image.yml`), nothing deployed.* Reviewed
the same day (two blockers, the host's credential and a provider leak) and corrected in place the same evening; the build
corrected it again where it settled a detail; its credential became a deploy key on wt-pacs the next afternoon (the owner);
the retracted lines are in §9. Sources were read on 2026-12-07 and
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
                              │  git push over SSH (a write deploy key on wt-pacs, born on the host; §4)
                              ▼
 cloud session ◄──fetch── wt-pacs: lab-host/results   (results/<job>/: status.json, out.txt, files)

 GitHub Actions (GitHub's machines) ──build──► ghcr.io/dary-dc/wt-pacs-{server,web}:<commit>
                                                    │  docker pull (public image, no login)
                                                    ▼
                                         lab host: compose up, the release's deploy
```

Who owns what: the owner owns the host, its setup (§6) and its deploy key; the runner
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
* **Answering.** `results/<id>/` on the branch `lab-host/results` of wt-pacs, an orphan (no history shared with the product,
  no `.github/`): `status.json` (`exit`, `started`, `ended`,
  `commit`, `script`, `timed_out`), `out.txt` (stdout and stderr, last 256 KiB), and what the script wrote to `$RESULTS`
  under `files/` (1 MiB at most, text only, symbolic links skipped). A refused job's status is `{"refused": "<why>"}` alone; a
  result §3 withholds keeps its status with `"scrubbed": false, "why": "<the kind found>"`, and nothing else. A job is answered
  when its `results/<id>/` exists. Its commit's author and committer are `lab-host <lab-host@invalid>`, never git's default
  (which would be `labrun@<the host's name>`). The runner pushes that branch alone, by an explicit refspec; a results
  commit holds no `lab/host/` script, so it vouches for no job (the check above; both tested).
  A row that uses a result copies the rows it cites into its evidence file, so the results branch is a mailbox, not the
  record.
* **A crash.** The runner writes `running/<id>` before it starts a job and removes it after. At start, a leftover file is
  answered `{"exit": null, "crashed": true}` and its worktree removed. Containers a job started are left as they are:
  `deploy.sh` means them to stay up; the next deploy replaces them.

## 3 · What a result never holds

The host's public and private addresses, its name, its provider's name, its kernel flavour, keys and tokens. The runner
replaces, in every file it commits and every file's path: the five identifying values of `/etc/wt-pacs-lab/env`
(`LAB_PUBLIC_ADDR`, `LAB_PRIVATE_ADDR` by `<addr>`; `LAB_NAME` and its parent domains down to two labels by `<name>`;
`LAB_PROVIDER`, `LAB_KERNEL_FLAVOUR` by `<provider>`), and what the machine calls itself (its hostname and FQDN, the search
and domain lines of `/etc/resolv.conf`, by `<host>`; each address of `hostname -I` by `<addr>`); an empty value and
`localhost` skipped. Each of those addresses is hidden also as reverse-DNS names spell it (`dig -x`, `getent hosts`,
`traceroute`, `ss -r`): reversed under `in-addr.arpa` or `ip6.arpa`, and an IPv4 one dashed (`ip-a-b-c-d`); these are names,
so a dashed address also masks a longer number that contains it (safe). A name is matched case-insensitively anywhere, so a short provider spelling also masks words that
contain it (safe, but the owner spells it as the kernel and DMI do); an address is matched whole, so `10.0.0.5` leaves
`10.0.0.50` alone. Then a second pass reads every path and text again and, if it finds one of those values, the prefix
`github_pat_`, `-----BEGIN` (which opens the deploy key's private file), or a global IPv4 or IPv6 address (Python's `ipaddress` `is_global`: loopback,
private, link-local `169.254/16`, shared `100.64/10`, `0.0.0.0` and the documentation ranges pass; octets over 255 are not
addresses, but a four-part version string with every part under 256, such as `2.40.3.1`, reads as one and withholds its
result if global: it fails closed, so expect a false refusal), the whole result is withheld: `{"scrubbed": false, "why": ...}`, naming the kind,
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
* **The credential: a deploy key on wt-pacs with write access, born on the host** (the owner, 2026-12-08 15:10 UTC: one
  repository now for convenience, the workflow secured after the week's goals). An ed25519 key made as `labrun` by the
  setup (§6): its private half never leaves the host, nothing is pasted, it does not expire. The runner uses it for one
  push, the results branch's; jobs are still read anonymously over HTTPS. **GitHub's host key is pinned**: the setup writes
  GitHub's published line into `labrun`'s `known_hosts`, checks its fingerprint against the published one before any
  connection, and ssh refuses any other key (`StrictHostKeyChecking yes`, `UpdateHostKeys no`). Quoted from GitHub's docs
  source, *GitHub's SSH key fingerprints*, read 2026-12-08: "`SHA256:+DiY3wvvV6TuJJhbpZisF/zLDA0zPMSvHdkr4UvCOqU` (Ed25519)" and "`github.com ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIOMqqnkVzrm0SdG6UOoqKLsabgH5C9okWi0dh2l9GKJl`"; the line's SHA-256 was
  recomputed here and matches (**derived**). The three credentials, compared on 2026-12-07 for what each can write and merge:

  | credential | writes | merges a pull request | cost | verdict |
  | --- | --- | --- | --- | --- |
  | fine-grained token | the repositories chosen for it: "Each token can be further limited to only access specific repositories" (*Managing your personal access tokens*) | yes, where it writes: Contents write carries "`PUT /repos/{owner}/{repo}/pulls/{pull_number}/merge` \| write" and "`POST /repos/{owner}/{repo}/merges` \| write" (*Permissions required for fine-grained personal access tokens*) | pasted once from the browser; renewed every 90 days | chosen 2026-12-07 on a second repository; replaced 2026-12-08 |
  | GitHub App | "The installation access tokens can be scoped to single or multiple repositories" | yes: the Apps' table lists the same merge rows under Contents | an app registered, its private key on the host, the runner minting an hour's token from it ("Installation access tokens expire after 1 hour") | the token's reach with more machinery |
  | deploy key (SSH), write | "an SSH key that grants access to a single repository" | yes, by a push to the base branch: "Deploy keys with write access can perform the same actions as an organization member with admin access, or a collaborator on a personal repository" | an SSH key born on the host (nothing pasted, no expiry); GitHub's host key pinned; outbound SSH | **chosen 2026-12-08**, on wt-pacs |

  The App's and the deploy key's quotes were opened by the fix's review (`claude/work-ledger:docs/queue/LAB-HOST-DESIGN-FIX-REVIEW.md`,
  2026-12-08, from GitHub's docs source).
* **What the key reaches: a trade, dated 2026-12-08.** Whoever holds the host can push, force-push or delete **every branch
  of wt-pacs not protected by a ruleset**, and merge a pull request by pushing its base branch. Through such a push, **theory**
  (not opened here): a branch carrying a workflow runs on GitHub's machines with the repository's secrets, and with an
  environment's when the branch matches its rule (`lab-host`'s admits `claude/net-check`, a branch the key can push; its
  secret is the host's own address). Not: the repository's settings, rulesets, keys or secrets' values outside a workflow,
  nor another repository. This adds no writer: whoever can push a job to wt-pacs already holds what the key gives (§4's
  first line); it adds a place the write lives, the host. The key is readable by every job (`labrun` owns it; the docker
  group is root anyway); the second pass withholds a result holding `-----BEGIN` (§3). Securing the workflow (rulesets,
  who may push what) is the owner's, after the week's goals.
* **`main`'s guard is a ruleset.** The ruleset *main* is active since 2026-12-08 15:41 UTC (read through the API at 16:10):
  on the default branch, deletion, non-fast-forward pushes and updates are restricted, with the repository's admin role
  as the one bypass. Whether a deploy key counts as admin there the docs do not say: on github.com deploy keys are not
  among the actors a bypass list can name (that line of *Creating rulesets for a repository* is for GitHub Enterprise
  Server alone), and the key acts as "a collaborator on a personal repository", which is not admin, so it is refused
  (**theory** until a push is tried). The older ruleset *protect main* is still disabled. The owner keeps merging into
  `main` as recorded (a pushed merge commit), as the admin.
* **The address.** It is never in a commit (§3). A client job that needs it reads the host's own env (on the host) or a
  repository secret (on GitHub's machines, for a client run there).

## 5 · The image and the first jobs

The host cannot build: the deploy images need more than 1 GB (**theory**: the Rust build alone). A workflow,
`.github/workflows/image.yml`, on push to `claude/release-v0` and by hand: "the 'Run workflow' button will be present if the
workflow file exists on the default branch. Once a workflow has run at least once, you can dispatch it against any branch or
tag via the GitHub API or GitHub CLI" (*Events that trigger workflows*), so after its first push run `gh` dispatches it
before it reaches `main`. It runs on `ubuntu-24.04` what the gate's deploy job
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
* `deploy.sh <commit> [mode] stats` and `path-stats.sh` (added 2026-12-09; `stats` last, after any mode: `host`, `published`,
  `pair <series> <exact series>`): the servers' own view of each session, quinn's
  path counters a second and its totals at the close
  ([`../adr/telemetry-server-pipeline.md`](../adr/telemetry-server-pipeline.md) §Path sampling). The workflow also pushes
  `wt-pacs-server:<commit>-stats`, the server built with `telemetry`; the product's tag never carries it (the gate's absence
  check). `stats` deploys that image with `lab/host/compose.stats.yml`, which turns the sampler on in both servers, rows in
  each container's `/tmp`. `path-stats.sh` renames each server's file and returns it as `$RESULTS/server.jsonl` and
  `exact.jsonl`; a measuring job collects after its run, inside the results' 1 MiB (about 3 000 rows, **derived** from
  ~330 B a row). The renamed copies stay in the container until it is recreated.
* `arms.sh slot_s=<s> blocks=<n> [stats] <arm>...` (added 2026-12-09): two or three server arms inside one job, so they
  share one runner run, one region and one path. An arm is a label (`A`, `AA` for the incumbent again) and the flags it adds
  to the deployed servers, one token each, from an allowlist: `--congestion`, `--initial-window-bytes`,
  `--send-window-follows-cwnd`, `--stream-mode` (`B:initial-window-bytes=38400`). Slots run ABBA for two arms, a Williams
  square and its mirrors for three (`lab/order.mjs`'s order); for each, every running server (`server`, `exact`) is
  recreated with its deployed command plus the arm's flags, and the slot is timed from both healthy for `slot_s` on the
  host's clock. `$RESULTS/switch.jsonl` holds a row a slot (arm, flags, `start` and `end` in UTC ms) and a `restored` row:
  the servers are recreated as deployed at the end, after a failure too. With `stats` each slot's path rows are taken
  before the next recreate, into `$RESULTS/slot-<n>-<arm>/`. A job lasts slots x (`slot_s` + one recreate, about 10 s,
  **theory**) and must fit `runner.py`'s hour. Two arms exist only in a `lab-levers` build, so the `-stats` tag is built
  with `telemetry lab-levers` (the gate tests that combination's flags parse under `--root`); `--send-window-follows-cwnd`
  sizes itself to each session's series, so it runs under the deploy's `--root`. On the runner, `lab/net-client/` checks for
  the job's length and `assign.py` places each check in a slot
  ([`net-client-actions.md`](net-client-actions.md) §4, *Server arms*). `arms.py` rebuilds the `host` mode's compose files; under a `published` or
  `pair` deploy they are not the deploy's (*not tested*), so an arms job runs on a `host` deploy.
* `ceiling.sh <seconds>`: what the path carries before any transport claim. `ceiling.py`'s server, standard-library
  Python (the host installs nothing), listens on TCP and UDP 4434 for that long; it refuses to start while 4434 is taken
  (the pair's exact server). A GitHub-hosted runner's net check with `"check": "ceiling"` in its `ask.json` runs the client:
  UDP echo at rest (RTT, loss), TCP each way, UDP each way at offered rates of 12.5 to 150 Mbit/s in 1 200-byte datagrams,
  the tests rotated a round. Each row joins both sides' counts with each side's CPU busy share and `/proc/net/snmp`'s UDP
  error deltas over the test, so a loss is told apart as link, host or runner. One test at a time; UDP is sent only to the
  address of the test's TCP connection, after a datagram from it carrying the test's token. The rates are the tool's, a
  Python loop, not the product's: the product's CPU at a rate is another measurement.
* `h3.sh <seconds> <series>...` (added 2026-12-10, H3-HOST-BUILD): arm S of the HTTP/3 comparison
  ([`../transport/delivery-prior-art.md`](../transport/delivery-prior-art.md) §8.1). nginx 1.29.8 from the `wt-pacs-web`
  image already on the host (built `FROM` the protocol's `nginx:1.29-alpine` digest, adding no module: `deploy/Containerfile`),
  run with `--network host` on TCP and UDP 4434 for that long with the protocol's config, then removed, on a failure and on
  the runner's `SIGTERM` too; it refuses to start while 4434 is taken, as `ceiling.sh` does. It serves the harness page
  (`lab/net-client/h3/`, with the product's `session.js`) and, for each series of `STUDIES` (or of `claude/h3-host-data:lab/host/h3-data/`),
  every frame as a file, every frame in order as one file and an MP4 beside the series if there is one, with a manifest of
  each frame's offset, length and SHA-256; it prints `nginx -V`, its config, the image's digest, W's server command and
  quinn's version, and returns the manifests and nginx's access log (each request's protocol, status and range). The
  certificate is the deploy's (`TLS_DIR`), read-only. `h3.sh place` copies that directory's series into `STUDIES` as root
  through the same image (`labrun` cannot write there), refuses one that differs from a file already there, and restarts the
  product's server so it lists them. The runner's side is `"check": "h3"` ([`net-client-actions.md`](net-client-actions.md) §4).

The series are not in the repository: the owner copies them into `STUDIES` once, as `deploy/README.md` §From an empty host
says; a job that fetches them is left for later. **1 GB** holds two servers and nginx only while the window budget and the
series stay small (**theory**; `kernel.sh` reports memory, `health.sh` the containers').

## 6 · The owner's one-time setup

**On GitHub.** Nothing before the host: the branch `lab-host/results` exists (an orphan holding a README, 2026-12-08), and
`main`'s ruleset is active (§4). During step 4 the block prints the key's public line and waits: in wt-pacs, *Settings →
Deploy keys → Add deploy key*, title `lab-host`, that line, *Allow write access* ticked; then Enter. The registry packages
are made public after the image workflow's first push: "When you first publish a package that is scoped to your personal
account, the default visibility is private" (*Configuring a package's access control and visibility*). The workflow's
push links them to wt-pacs, unless one was pushed by hand before: "the `GITHUB_TOKEN` will not have permission to push
the package if you have previously pushed a package to the same namespace, but have not connected the package to the
repository" (*Working with the Container registry*); such a package is connected to wt-pacs first (not checked here).

**On the host**, a fresh Ubuntu 24.04: the block saved as a file, its first lines filled in, and run as `sudo bash setup.sh`
(pasted into a terminal without bracketed paste, step 4's `read` would take the next pasted line as its Enter: the fix's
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
apt-get update && apt-get install -y iptables-persistent git certbot python3 ethtool openssh-client

# 2. the host firewall, saved before Docker exists: Docker writes its own rules at each start, and they are never saved.
#    INPUT and FORWARD are ours; every other chain and table the image ships is kept, its file saved first as rules.v4.image
R=/etc/iptables/rules.v4
[ -e "$R.image" ] || { if [ -e "$R" ]; then cp "$R" "$R.image"; else : > "$R.image"; fi; }
OURS=':INPUT DROP [0:0]
:FORWARD ACCEPT [0:0]
-A INPUT -i lo -j ACCEPT
-A INPUT -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT
-A INPUT -p tcp -m multiport --dports 22,80,443,4433,4434 -j ACCEPT
-A INPUT -p udp -m multiport --dports 4433,4434 -j ACCEPT'
awk -v ours="$OURS" '/^\*filter/ { f = 1; seen = 1 }
  f && /^(:|-A )(INPUT|FORWARD) / { next }
  f && /^COMMIT/ { print ours; f = 0 }
  { print }
  END { if (!seen) print "*filter\n" ours "\nCOMMIT" }' "$R.image" > "$R"
iptables-restore < "$R"                          # loaded at each boot before Docker; never `netfilter-persistent save` again

# 3. Docker, and the runner's user (the docker group is root on this host, §4)
apt-get install -y docker.io docker-compose-v2
useradd --system --create-home --home-dir /var/lib/wt-pacs-lab --shell /bin/bash --groups docker labrun
sudo -u labrun git clone https://github.com/dary-dc/wt-pacs /var/lib/wt-pacs-lab/src
sudo -u labrun git -C /var/lib/wt-pacs-lab/src checkout -q --detach "$BUILD"
sudo -u labrun git -C /var/lib/wt-pacs-lab/src worktree add -q --detach /var/lib/wt-pacs-lab/runner "$BUILD"

# 4. the deploy key, born here for the results branch (§4), after GitHub's host key is pinned and checked
SSH=/var/lib/wt-pacs-lab/.ssh; install -d -o labrun -m 0700 "$SSH"
echo 'github.com ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIOMqqnkVzrm0SdG6UOoqKLsabgH5C9okWi0dh2l9GKJl' |
  install -m 0644 -o labrun /dev/stdin "$SSH/known_hosts"
[ "$(ssh-keygen -lf "$SSH/known_hosts" | cut -d' ' -f2)" = 'SHA256:+DiY3wvvV6TuJJhbpZisF/zLDA0zPMSvHdkr4UvCOqU' ]
printf 'Host github.com\n  IdentityFile ~/.ssh/lab-host\n  IdentitiesOnly yes\n  StrictHostKeyChecking yes\n  UpdateHostKeys no\n' |
  install -m 0600 -o labrun /dev/stdin "$SSH/config"
sudo -u labrun ssh-keygen -q -t ed25519 -N '' -C lab-host -f "$SSH/lab-host"
cat "$SSH/lab-host.pub"
read -rp 'add the line above to wt-pacs as a deploy key, write access ticked, then press Enter: '
sudo -u labrun git clone -q --single-branch --branch lab-host/results git@github.com:dary-dc/wt-pacs.git /var/lib/wt-pacs-lab/results

# 5. the scrubber's list (§3) and the runner's paths
install -d -o labrun -m 0700 /etc/wt-pacs-lab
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

A provider's image can ship chains of its own that the instance depends on, an `OUTPUT` chain among them; step 2 replaced the file whole, removing them, until 2026-12-08 (§9). Step 2 is dry-run in a network namespace on a file with such a chain, on a stock Ubuntu file and on none (`claude/work-ledger:docs/queue/LAB-HOST-SETUP-KEEP-CHAINS.md`). Each step is **theory** until a fresh host runs it; the runner itself is tested against local repositories (§8). The renewal hook runs as root from a file `labrun`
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

The host's path, about 53 Mbit/s each way over UDP and 45–47 over one TCP flow from GitHub-hosted runners, capped outside both
machines' kernels each way (corrected 2026-12-09: not at the host itself; [`../transport/evidence/host-ceiling.md`](../transport/evidence/host-ceiling.md), 2026-12-09), bounds every throughput claim
made through it; its one vCPU bounds the server's CPU-heavy cells (a fill's pacing, many sessions). One host, one region,
one provider's network: a measurement through it speaks for that path. The runner is tested by `lab/host/runner_test.py` (in
the gate) against a local git repository standing for wt-pacs (`main`, `lab-host/jobs`, an orphan `lab-host/results`) and the
host's two clones of it, stub job scripts and made-up host values, with every check and every claim of §2 mutated but `--kill-after` (a test of it
waits 30 s); nothing has run on a host, under
systemd, or against GitHub: the pin, the deploy key's push and outbound SSH from the provider's network are **theory** until
the setup runs. Open: whether 1 GB runs the two servers with the release's series (§5).

## 9 · Corrections (2026-12-07, after the review)

| Retracted | What is true |
| --- | --- |
| "Not: open or merge a pull request (no Pull requests permission)" (§4) | Contents write carries the merge endpoint; a token on wt-pacs could have merged any pull request marked ready. The token then wrote wt-pacs-lab alone; since 2026-12-08 a key writes wt-pacs (the last row). |
| The host's credential on wt-pacs, bounded by two rulesets the owner sets (§4) | No credential on wt-pacs; the rulesets are not needed against the host. Reversed 2026-12-08 (the last row): `main`'s ruleset is the guard. |
| "Without the Workflows permission it cannot change `.github/workflows/`" of wt-pacs, open for the review (§4) | Moot: the token could not write wt-pacs at all. Since 2026-12-08 the key can (the last row). |
| `kernel.sh` reports `uname -r` and "the CPU" (§5) | On a cloud image both can name the cloud: the upstream version, `nproc` and `MemTotal` only; the provider's name and the kernel flavour are on the scrubber's list. |
| "its cargo cache warm" (§5) | The build ran cold: the job restores the cache after it, and Docker's build does not see it. |
| The fork-object check, **theory** (§2) | Sourced (*About permissions and visibility of forks*), and the fetch must prune. |
| The setup block of §6, as first written | It could not take a fresh host to a deploy: no name or certificate, no deploy variables in a fresh worktree, a root-owned clone, a package prompt, Docker's rules saved into the boot rules, the token in the shell's history. Each is fixed above. |
| The self-hosted warning cited from *Security hardening for GitHub Actions* | The page moved: *Secure use reference*. |
| The runner `lab/host/runner.sh`, installed as a copy in `/usr/local/bin` (§1, §6; the build, 2026-12-08) | `lab/host/runner.py`, run from a worktree pinned at the owner's commit: the same guarantee (no job moves it) and the scrub's shared module beside it, with no install step. |
| The deploy key "merges a pull request: not by the API" (§4) | It merges by pushing to the base branch, as a collaborator can (the fix's review); it matters again since 2026-12-08, the key being on wt-pacs (§4). |
| The second pass's IPv4 rule, a list of private and documentation ranges (§3) | `is_global`, which also passes `0.0.0.0`, `169.254/16` and `100.64/10`. It reads a four-part version string with every part under 256 as an address, and withholds the result if global (corrected 2026-12-08, the build's review, m3; it read "no version string"). |
| An address is hidden in its dotted forms (§3) | Also dashed and reversed, as reverse-DNS names spell it: the dashed form passed both passes (the build's review, M1; fixed 2026-12-08). |
| `workflow_dispatch` only once the file is on the default branch, **theory** (§5) | The button only; the API and `gh` dispatch it on any branch once it has run (*Events that trigger workflows*, read 2026-12-08). |
| `read -rs TOKEN` in a pasted block (§6) | `read -rsp`, the block run as a file (the fix's review, m1). |
| A fine-grained token on a second repository, `wt-pacs-lab`, alone; results on its default branch; "whoever holds the host cannot write wt-pacs at all" (§1, §2, §4, §6) | A write deploy key on wt-pacs born on the host, results on wt-pacs's `lab-host/results` (the owner, 2026-12-08 15:10 UTC). The token's steps, file and check are gone; the key reaches every branch of wt-pacs no ruleset protects (§4). |
| Step 2 writes `rules.v4` whole (§6) | It keeps every chain and table the image ships, replacing `INPUT` and `FORWARD` alone, and saves the image's file first as `rules.v4.image`: the first host's image had an outbound chain of its own, which the whole file would have removed (`claude/work-ledger:docs/queue/VM-SETUP.md`, 2026-12-08). |

## 10 · A link profile on the egress

*Built 2026-12-09 (`claude/host-link-profile`), nothing run on the host.* *Corrected 2026-12-10*: installed on the host by the coordinator at `claude/egress-replace` `2641933f7`; the reviewed helper's `tc qdisc add ... root` was refused there, since the host's root qdisc is an `fq` with a handle of its own, so `apply` now uses `replace`. `add` is refused only over a root qdisc with a nonzero handle, one set by hand or a tool; a device's default root has handle `0:` and is replaced either way (`net/sched/sch_api.c`, `tc_modify_qdisc`, v6.8: "`/* It may be default qdisc, ignore it */ if (q && q->handle == 0) q = NULL;`", then "`NLM_F_REPLACE needed to override`"; **theory**, read from the source, not checked on the host). So `apply` replaces whatever root the device has, and `clear` leaves the device's default, not a root someone set before. A measuring row puts one named profile of
[`../transport/link-profiles.md`](../transport/link-profiles.md) §4 on the host's egress for its own run, with a job
`link-profile.sh <profile> <hold_s>`: the profile on, held `hold_s` seconds (1 to 3 600) while the clients run, then off.
Its results are `profile.csv` (`applied` and `cleared`, UTC ms on the host's clock, so rows are assigned by the host's log,
as a switch of server arms is) and `qdisc.txt` (`tc -s qdisc show`: packets sent and dropped by the profile; no
interface name).

| profile | netem, one way on the server's egress | from |
| --- | --- | --- |
| `lte-40` | `delay 19ms rate 40mbit limit 2640 loss 0.1%` | §4's 4G / LTE form, `delay 19ms rate 50mbit limit 3300 loss 0.1%`, its rate capped at 40 Mbit/s: the path's own cap is about 53 Mbit/s and outside the host (`claude/host-ceiling:docs/transport/evidence/host-ceiling.md`), so a profile is the bottleneck only below it (**derived**, `claude/work-ledger:docs/queue/TRANSPORT-HOST-PROGRAM.md`); `limit` keeps §4's queue in time, 3 300 × 12 000 bit ÷ 50 Mbit/s = 0.79 s, × 40 Mbit/s ÷ 12 000 bit = 2 640 packets (**derived**). §4's 40 ms outage every 30 s is **not applied**: a timed change, which nothing asks for yet |
| `outage` | `loss 100%` | total loss; its length is the job's `hold_s` (the outage question's 3, 5, 60 and 300 s) |

*Added 2026-12-10 (PROFILES-OF-INTEREST)*: seven more, each capped under the path's ~53 Mbit/s so the profile is the bottleneck,
and each for a decision in front of us. Every one adds to the real path, whose RTT at rest is 114-161 ms from the runners
(`claude/release-v0:docs/transport/evidence/host-ceiling.md`, *measured*): a delay below is added to it, never the whole RTT.
The queue of the 40 Mbit/s forms is 667 packets, 200 ms at that rate (667 × 12 000 bit ÷ 40 Mbit/s, **derived**), a **pick**
between the measured home Wi-Fi's tail drop at 22 / 40 / 96 ms ([`../transport/link-profiles.md`](../transport/link-profiles.md) §1)
and `lte-40`'s 0.79 s; the same in all four so that only the loss differs between them. *Corrected 2026-12-10 (PROFILES-OF-INTEREST-FIX, its review's B1)*: netem's `limit` counts every packet it holds, those still
in their delay as well as those waiting for the rate (`net/sched/sch_netem.c`, v6.8: "`/* internal t(ime)fifo qdisc uses t_root
and sch->limit */`"; enqueue drops on "`if (unlikely(sch->q.qlen >= sch->limit)) {`"; `tfifo_enqueue` counts with
"`sch->q.qlen++;`"), and with a rate a packet behind a backlog has its delay reduced by it ("`delay -= last->time_to_send - now;`",
"`delay = max_t(s64, 0, delay);`"), so a packet waits the larger of its delay and the backlog (**theory**, read from the source).
So a form with a delay needs rate × (delay + queue) packets to keep the same queue beyond its delay: `far-40` 40 Mbit/s × 0.3 s ÷
12 000 bit = **1 000** (667 held 100 ms of delay and 100 ms of queue), `deep-18` 18 Mbit/s × 0.823 s ÷ 12 000 bit = **1 235**
(1 200 held 777 ms of queue, not 800) (**derived**). `lte-40`'s 2 640 hold 19 ms of its delay too (0.77 s of queue, not 0.79), left
as reviewed. A burst of 900 datagrams of 1 200 B comes back whole from both (the check below), which the old limits fail for `far-40`.

| profile | netem (and below it), one way on the server's egress | for which decision | from |
| --- | --- | --- | --- |
| `clean-40` | `rate 40mbit limit 667` | the control of every profile below: the same tree, cap and queue, no loss; the clean cell of the HTTP/2 and HTTP/3 arms (H2-ARM-DESIGN) | the cap and queue above; no loss, as the phone's measured Wi-Fi, where every loss "had its round trip rise first" (`docs/phone-rows/README.md`) |
| `loss1-40` | `rate 40mbit limit 667 loss 1%` | the controller (T1: `bbr` against `cubic-restart` under random loss, so far measured on the relay only); HTTP/2's head-of-line blocking under loss against HTTP/3 (H2-ARM-DESIGN) | 5G mmWave's 99th percentile of loss: "low packet loss rates, with the 50%, 75%, and 99% percentiles being 0.01%, 0.1%, and 1.2%, respectively." (Narayanan et al., WWW 2020 §4, as quoted in [`../transport/link-profiles.md`](../transport/link-profiles.md) §1) |
| `loss3-40` | `rate 40mbit limit 667 loss 3%` | the same, at the top of the relay's range: "In a browser under 1–3 % random loss BBR fills 12–19× faster" ([`../transport/transport-conclusions.md`](../transport/transport-conclusions.md), the controller's row) | that measured range; no phone source gives a random loss this high (*a pick*) |
| `burst1-40` | `rate 40mbit limit 667 loss gemodel 0.26% 25.8%` | whether bursty loss changes the controller's and the head-of-line readings against `loss1-40` at the same average | Nielsen, Leyva-Mayorga and Popovski, arXiv 1909.03875v1 (read 2026-12-10, <https://arxiv.org/pdf/1909.03875v1>): "We use the simple Gilbert-Elliott model for burst errors and estimate its parameters based on experimental measurement traces from LTE and Wi-Fi packet transmissions collected over several days."; Table I, "Estimated Gilbert-Elliott model parameters given l = 38.25 ms": LTE p̂ 0.0178516, r̂ 0.257756. Kept: r, so a run of losses averages 1 ÷ 0.258 = 3.9 datagrams (**derived**); p set to 0.01 × r ÷ 0.99 = 0.26 % so the average is `loss1-40`'s 1 % (**derived**). **Assumed**: their errors are lateness, not loss ("the measurement traces did not reveal any actual packet losses"), and a run counts datagrams, so it lasts longer in time at a lower sending rate. *Corrected 2026-12-10 (PROFILES-OF-INTEREST-FIX, its review's M1)*: the source's step is one probe, "sending small (128 bytes) UDP packets every 100 ms" (§III), so its runs of 3.9 are about 0.39 s of lateness; here a run is 3.9 datagrams, about 1.2 ms at 40 Mbit/s with 1 500 B (**derived**). The form is a bursty loss at the datagram's scale, with the source's run length in datagrams; it is not the radio's burst in time |
| `deep-18` | `delay 23ms rate 18mbit limit 1235` (*corrected 2026-12-10*: was `limit 1200`) | whether ranked streams (asks first) cost the rest of a download behind a deep queue on a real path (RANKED-LEVERS, MODES-ONE-WINDOW; `claude/ranked-deep-cause:docs/adr/stream-shape.md`) | the relay's DEEP18 ("23 ms, 18 Mbit/s, `--queue-ms 800`", the same file); `limit` keeps its 800 ms: 18 Mbit/s × 0.8 s ÷ 12 000 bit = 1 200 packets (**derived**) (*corrected 2026-12-10*: 1 235, the 800 ms beyond its 23 ms of delay, the paragraph above). Not the relay's form whole: its 23 ms was each way on a 0 ms path, here it is added one way to 114-161 ms, so the queue is 5 times the path's BDP here (1.8 MB against ~0.36 MB at 160 ms, **derived**) where it was 20 times on the relay |
| `far-40` | `delay 100ms rate 40mbit limit 1000` (*corrected 2026-12-10*: was `limit 667`) | what is bound by round trips: an exact frame asked after a silence (5-8 round trips of slow start, [`../transport/link-profiles.md`](../transport/link-profiles.md) §2) and the initial window (T2), read against `clean-40` on the same path | a **pick**: it doubles the path's measured RTT to about 314-361 ms (**derived**) (*corrected 2026-12-10, PROFILES-OF-INTEREST-FIX, its review's B1*: the delay is on the server's egress alone, one way, so it adds 100 ms to the round trip: 114-161 + 100 = **214-261 ms**, ×1.6-1.9, **derived**; 100.5 ms **measured** by the review's echo in the test's namespaces, which have no path delay; and its queue is now `clean-40`'s 200 ms beyond the delay, so the comparison changes one thing), still below the loaded cellular RTT the sources give (world p10 405 ms, Ookla tiles, §1 there): a reader far from the server at rest, not a loaded radio |
| `policer-10` | `limit 1000`, and above it, after the splitter, `police rate 10mbit burst 32kb mtu 64kb conform-exceed drop` (*corrected 2026-12-23*: was a `tbf rate 10mbit burst 32kb limit 3kb` below netem, the paragraph below) | the controller under a policer (T1's path part: HOST-CC-POLICER never met one, the path's cap not being a tight policer, `claude/host-cc-policer:docs/transport/evidence/controller-real-path.md`) | Flach et al., *An Internet-Wide Analysis of Traffic Policing*, SIGCOMM 2016 (read 2026-12-10, <https://research.google/pubs/an-internet-wide-analysis-of-traffic-policing/>): "Traffic policing refers to the enforcement of a rate limit by dropping any packets that exceed the rate (with some allowance for bursts)."; "we find that, depending on region, up to 7% of lossy transfers are policed. Loss rates are on average 6× higher when a trace is policed"; the bucket: "90% of the traces tagged as policed temporarily sustain larger bursts of 30 kB or more"; the rate, one of their lab's ("policing rates to 0.5, 1.5, 3, and 10 Mbps"), and of the field's "often at throughput rates below what would be necessary for HD video delivery". No queue: each datagram passes or drops as it arrives (*corrected 2026-12-23*: was `limit 3kb`, two datagrams of queue, a **pick**) |

The policer is a `matchall` filter's `police` on a `prio` between the splitter and netem, so it judges each datagram once, as
it arrives. *Corrected 2026-12-23*: it was a `tbf … limit 3kb` below netem, which judged no datagram on arrival: netem moves
every packet that is due into its child before it hands one on (`net/sched/sch_netem.c`, `netem_dequeue`, **theory** read
from the source), so a send of n datagrams reached a queue of two at once and lost all but two whatever the bucket held
(**measured** on a GitHub-hosted runner, kernel as the run logs it: sends of 3, 7, 24 and 32 datagrams of 1 200 B, the
bucket full, arrived 2 each in 5 of 5 trials). A `police` before the device's segmentation (`clsact` egress) judges a
send whole instead, a bundle policer (**measured**, same probe: 3, 7 and 24 whole, 32 none, 20 decisions for 330
datagrams). Now, on the same runner (kernel 7.0.0-1020-azure, iproute2 6.1.0): 3, 7 and 24 arrive whole and 32 arrives 26
(32 kB ÷ 1 242 B on the wire = 26.4, **derived**) in 5 of 5 trials, and matchall's rule hits are 330 for 330 datagrams (the
action's own packet count counts a bundle's datagrams, so it cannot tell). The check is in `lab/host/egress-profile_test.sh`,
run by `.github/workflows/policer-profile.yml` with both as mutants, each failing it (run 51278658988, rows in
`lab/host/rows/policer-profile-2026-12-23/`). Rows measured
under the old `policer-10` measured that queue, not a policer: [`../transport/evidence/h3-fetch.md`](../transport/evidence/h3-fetch.md).
**Tested** as the
two above, in the same namespaces (*measured* on a GitHub-hosted runner, PROFILES-OF-INTEREST): each profile's arguments as
`tc` shows them; `clean-40` returns a burst of 200 datagrams of 1 200 B whole, spread over 35 ms or more (48 ms at 40 Mbit/s, **derived**), and adds under 10 ms; `policer-10` returns 20 to
120 of the same burst; `far-40` adds 100 ms or more, `deep-18` 23 to 100 (*added 2026-12-10, PROFILES-OF-INTEREST-FIX*: and both return a burst of 900 datagrams of 1 200 B with at least 890 back, which `far-40`'s old 667 and a `deep-18` of 12 fail); over 5 000 numbered echoes `loss1-40` loses 15 to 90
in runs averaging under 1.5, `loss3-40` 100 to 220, and over 10 000 `burst1-40` 30 to 200 in runs averaging 2 or more. Each
check was mutated and failed on its mutant, with and without the argument checks. **Not tested**: each form's effect on a
transfer (rates, queues, a controller's response), which is the measuring rows'; the host's own drops under 53 Mbit/s add to
every form's (0 to 0.8 % down at 50 offered, `host-ceiling.md`).

**Only the product's ports.** The profile takes the packets whose source port is 443, 4433 or 4434 (`tc` `u32` on IPv4,
at the fixed offset of a header without options); everything else leaves as before. So the host's control path, the
runner's fetch over HTTPS and its push over SSH and the coordinator's SSH, keeps its link through an outage, and the job
pushes its own results. The page's 443 is a port Docker publishes; its replies reach the qdisc with source port 443
because the NAT is undone before a packet is queued for the device (**theory**, not checked on the host).

**A GSO send is split before netem.** netem draws its loss once a packet the stack hands it, and splits a GSO packet only to
corrupt it (`net/sched/sch_netem.c`, `netem_enqueue`, v6.8: "`/* Drop packet? */ if (loss_event(q)) {`" drops the whole
`skb`; "netem can't properly corrupt a megapacket (like we get from GSO), so instead when we statistically choose to corrupt
one, we instead segment it"). The server sends up to 24 datagrams a `sendmsg` ([`../transport/design.md`](../transport/design.md),
GSO cap), so 0.1 % would have dropped bursts of up to 24. A `tbf` above netem, at 10 Gbit/s with a burst of the device's MTU
plus 64 bytes, segments every larger GSO packet (`sch_tbf.c`, `tbf_enqueue`, v6.8: "`if (qdisc_pkt_len(skb) > q->max_size) {
if (skb_is_gso(skb) && skb_gso_validate_mac_len(skb, q->max_size)) return tbf_segment(skb, sch, to_free);`"), so netem's
loss and `limit` count datagrams and TCP segments, as §4's forms assume.

**Always removed**, three ways, each tested but the reboot:

* the job's `EXIT` trap, at its end, on a failure and on the runner's `SIGTERM` (bash runs it at once on that signal, during
  the hold's `sleep`: the test sends it);
* the helper's own deadline, for a `SIGKILL` (the runner's, 30 s after its `SIGTERM`) or a crash: `apply` takes a deadline
  (the job passes `hold_s + 60`) and starts a root process in its own session that clears the profile then, which `labrun`
  cannot kill; `clear` or a later `apply` cancels it;
* a reboot: a qdisc is the running kernel's state, and nothing saved puts it back (the deadline's process id is in `/run`, a
  `tmpfs`), **theory**.

`clear` removes the root qdisc only when it is the helper's (handle `7a70:`), and the kernel restores the device's default.

**The privilege, and why this one.** A qdisc needs `CAP_NET_ADMIN`. `labrun` gets one `sudo` line for one root-owned file,
`/usr/local/sbin/wt-pacs-egress-profile`, a copy of `lab/host/egress-profile` at a reviewed commit, installed by the
coordinator. It takes `apply <profile> <deadline_s>` (the names above, a deadline of 1 to 3 700 s), `clear` and `show`,
and changes only the root qdisc of the default route's device. *Added 2026-12-10 (H2-ARM-BUILD):* `route-bbr <ipv4>
<deadline_s>` and `route-clear`, for [`../transport/delivery-prior-art.md`](../transport/delivery-prior-art.md) §8.1.1's
BBR blocks: one route at a time to one IPv4 address that the host reaches by its default route (so no local, container or
connected address is rerouted), `proto 122` and `congctl lock bbr`, so TCP to that peer alone uses BBR; removed by its own
deadline as a profile is, by `route-clear`, and never by `clear`. The installed copy needs reinstalling from the reviewed
commit before a job uses the verb. A job cannot change what runs as root through it: the copy is
root's, and a newer helper is installed again by hand. Not chosen: `CAP_NET_ADMIN` on `labrun` or a capability on `tc`
(every interface and qdisc, and the rest of netlink); the docker group, which `labrun` is in and which is root already (§4),
so `docker run --network host --cap-add NET_ADMIN` would need no change on the host, but leans on the privilege the
workflow's securing should take away. So the line adds nothing `labrun` lacks today, and is the one grant left if the docker
group goes. The helper has no `.sh` name, so the runner refuses it as a job (§2).

**The coordinator's one-time change**, over SSH, when no measurement holds the host (`claude/work-ledger:docs/queue/HOST-LOCK.md`), `C` the reviewed commit holding the helper:

```bash
set -euo pipefail
C=<the reviewed commit>
sudo -u labrun git -C /var/lib/wt-pacs-lab/src fetch -q origin
sudo -u labrun git -C /var/lib/wt-pacs-lab/src show "$C:lab/host/egress-profile" |
  sudo install -o root -g root -m 0755 /dev/stdin /usr/local/sbin/wt-pacs-egress-profile
echo 'labrun ALL=(root) NOPASSWD: /usr/local/sbin/wt-pacs-egress-profile' |
  sudo install -o root -g root -m 0440 /dev/stdin /etc/sudoers.d/wt-pacs-egress-profile
sudo visudo -cf /etc/sudoers.d/wt-pacs-egress-profile
sudo modprobe -a sch_prio sch_tbf sch_netem cls_u32 ||
  { sudo apt-get install -y "linux-modules-extra-$(uname -r)" && sudo modprobe -a sch_prio sch_tbf sch_netem cls_u32; }
sudo -u labrun sudo -n /usr/local/sbin/wt-pacs-egress-profile apply lte-40 30
sudo -u labrun sudo -n /usr/local/sbin/wt-pacs-egress-profile show
sudo -u labrun sudo -n /usr/local/sbin/wt-pacs-egress-profile clear
```

Undone by `sudo rm /etc/sudoers.d/wt-pacs-egress-profile /usr/local/sbin/wt-pacs-egress-profile`.

**Tested** by `lab/host/egress-profile_test.sh` (in the gate where root or `sudo -n` and the kernel's `prio`, `tbf`, `netem`
and `u32` exist: a GitHub-hosted runner has them, a cloud session's container does not, so the gate skips it there and says
so): two network namespaces joined by a veth pair, the helper on the server side's default route, echo servers on UDP 4433
and 5000 and TCP 443 and 5000. Refusals change nothing; `lte-40` delays UDP 4433's echo by its 19 ms and leaves 5000's;
under 50 % loss set on the helper's netem, GSO sends of 10 datagrams arrive in part, not all or none (netem's packet
counter counts a GSO packet's segments, so it cannot show the split); `outage` drops UDP 4433 and TCP 443's handshake and leaves 5000's;
`clear`, the deadline, a second `apply` cancelling the first's deadline, a foreign root qdisc left by `clear`, `apply` over a root `fq` with a handle (added 2026-12-10); the job's end
and its `SIGTERM` remove the profile and log both. Each claim was mutated and the test failed on each mutant. **Not
tested**: a `SIGKILL` of the job (the deadline it relies on is tested alone), a reboot, the `sudo` line, Docker's NAT and the
host's MTU (the burst follows it) on the host, and the rate's and the queue's behaviour under load, which are netem's own and
not measured here.
