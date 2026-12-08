state: done
started: 2026-12-08 01:31 UTC
heartbeat: 2026-12-08 01:48 UTC
by: uaYX3itT
outputs: claude/lab-host 70a17c3b5 (from 93896d97a; claude/net-check 2f0888b20 merged in at 10344df28): lab/host/{runner.py,runner_test.py,kernel.sh,health.sh,deploy.sh,wt-pacs-lab.service}, .github/workflows/image.yml, the test in scripts/gate.sh, docs/design/lab-host.md corrected in place (§9 rows added), deploy/README.md's ufw line, docs/lines/transport.md; the mutants in docs/queue/LAB-HOST-BUILD/mutate.py; LAB-HOST-BUILD-REVIEW appended to docs/queue-2026-12-05.md. No PR (the row names none). Nothing deployed, no workflow run, no repository created.
## Resume
Done 2026-12-08 01:48 UTC. Nothing to resume. Next: LAB-HOST-BUILD-REVIEW (blind, a session that wrote none of it); then the owner's setup below;
the image workflow's first run once claude/release-v0 carries claude/lab-host (the gather's).

## The owner's setup, ready to paste

**On GitHub, first** (github.com, signed in as the owner):
1. New repository `wt-pacs-lab`, **public**, *Add a README* ticked (so `main` exists). Its Settings → Actions → General →
   *Disable actions*.
2. Settings (your account) → Developer settings → Fine-grained tokens → *Generate new token*: resource owner you; repository
   access *Only select repositories* → `wt-pacs-lab`; Repository permissions → *Contents: Read and write* (Metadata read comes
   with it); expiration 90 days (a choice). Copy it; it is pasted once, at step 4 of the host's block.
3. Nothing changes in wt-pacs. After the image workflow's first push (below), Packages → `wt-pacs-server` and `wt-pacs-web` →
   Package settings → *Change visibility* → Public, so the host pulls them with no login.

**On the host** (a fresh Ubuntu 24.04, with a DNS name whose A record is its public IPv4, and at the provider: TCP 22 from your
addresses only, TCP 80 and 443, UDP and TCP 4433 and 4434 from anywhere, nothing else). Save the block as `setup.sh`, fill in
the six `<...>` values on its lines 3-5 (`BUILD` is filled: this build's commit), run `sudo bash setup.sh`, and type the token
at its prompt. Then copy the series into `/srv/wt-pacs/studies` and `chmod -R a+rX` them (`deploy/README.md` §From an empty host).
Check: `systemctl status wt-pacs-lab` active, `journalctl -u wt-pacs-lab` with no "pass failed" line after a minute.

```bash
set -euo pipefail
# 1. the host's values; none is ever committed
DOMAIN=<the name>; PUBLIC_ADDR=<the public IPv4>; PRIVATE_ADDR=<hostname -I's address, which the server binds>
PROVIDER=<the provider's name, as the kernel and the DMI strings spell it>; EMAIL=<the owner's address, for the authority>
FIRST=<the series the page preloads>; BUILD=70a17c3b537b072f68f36054d1621299077b1941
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

## The first jobs, ready to ask

A session asks a job by a commit on wt-pacs's `lab-host/jobs` (it needs leave to push that branch; the first ask creates it)
and reads the answer from wt-pacs-lab within about a minute of the push (the runner fetches every 60 s), plus the job's time:

```bash
git fetch origin lab-host/jobs && git switch lab-host/jobs || git switch --orphan lab-host/jobs   # the first ask creates it
C=<a commit of a wt-pacs branch that has lab/host/>; ID=$(date -u +%Y%m%d-%H%M)-kernel
mkdir -p jobs && printf '{"commit": "%s", "script": "kernel.sh", "args": [], "timeout_s": 120}\n' "$C" > "jobs/$ID.json"
git add jobs && git commit -m "job $ID" && git push origin lab-host/jobs
git fetch https://github.com/dary-dc/wt-pacs-lab main && git show "FETCH_HEAD:results/$ID/status.json" "FETCH_HEAD:results/$ID/out.txt"
```

1. **kernel.sh** at `C=70a17c3b537b072f68f36054d1621299077b1941` (claude/lab-host), `timeout_s` 120: runs as soon as the host is
   set up, no image needed. Answers the sysctls, the GSO/GRO lines, the upstream kernel, nproc, MemTotal (T7, the UDP buffers).
2. **deploy.sh** with `"args": ["<R>"]`, `C=<R>`, `timeout_s` 900, where `<R>` is the first `claude/release-v0` commit that
   carries this branch and whose *image* workflow run is green (its images are tagged with it). Before that, it answers exit 3,
   "has not built this commit".
3. **health.sh** at the same `C`, `timeout_s` 120, after 2: the page, the list, the series' transport file at the host's own
   address, each container's health and memory (whether 1 GB holds, §5). Then NET-CHECK's run from outside (its own steps).

## Result
1. **Built** on `claude/lab-host`: `lab/host/runner.py` (the reviewed pull runner, in Python, run from a worktree the owner pins, §9),
   `kernel.sh`, `health.sh`, `deploy.sh`, its unit; `.github/workflows/image.yml` (release-v0 pushes, `packages: write` on its job alone).
2. **Reused** NET-CHECK-BUILD's `lab/net-client/scrub.py` (`IPV4`, `IPV6`, `is_global`, `names`), `claude/net-check` merged in, unchanged.
   m1 and n1-n5 taken; the page's newly sourced cells quoted; `deploy/README.md`'s ufw line points to the iptables way.
3. **Tested**: `lab/host/runner_test.py`, 14 claims in the gate (the allowlist, a pruned branch's commit, the scrub and its second
   pass, the result path through two local repositories, `kernel.sh` on stubs); **35 mutants, all killed** (`mutate.py` here).
   The real entry point ran one job end to end, as this session's user (creating `labrun` was refused here).
4. **Gate**: stops at its prerequisites here (no WASM build); its steps covering the change ran green. The product is untouched.
Fixtures and limits: local repositories, stub scripts, made-up host values; never on a host, under systemd or against GitHub;
the setup block is **theory** until a fresh host runs it; `image.yml` has not run (it triggers on `claude/release-v0`).

**For the owner, in plain words.** A small program on your VM will check this repository for job requests every minute, run only the
approved scripts, and post the results to `wt-pacs-lab`. Before posting, it removes your VM's address, name and provider, then
checks again; if anything is left, it posts only "withheld" and why. I broke it on purpose 35 ways and the tests caught every one.
To start: the repository, the token, then one script on the VM (above). The kernel report can run at once; deploying waits for
the images, which are built once the release branch includes this work.
