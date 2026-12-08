state: done
started: 2026-12-08 03:05 UTC
heartbeat: 2026-12-08 03:19 UTC
by: t2dg3BPr
outputs: this file (findings); the review's mutants and probe job in docs/queue/LAB-HOST-BUILD-REVIEW/; claude/lab-host 3b8601f5f (docs/lines/transport.md, the review noted); nothing appended to the queue (no blocker); nothing built, deployed or run on GitHub
## Resume
Done 2026-12-08 03:19 UTC. Reviewed claude/lab-host at 70a17c3b5. Next: the owner's setup (LAB-HOST-BUILD.md), with n5's quoting
in mind; M1 and m1-m4 for the next change to lab/host/ or the page (no row holds them yet: the coordinator's to queue).

## Result
1. **No blocker.** Only `lab/host/<name>.sh` at a wt-pacs branch commit runs: a tag-only commit (as a fork's) and a pruned
   branch's commit were refused by the runner itself, run as `labrun` (n1: a symlink). 35/35 build mutants killed; 7 of 14 of mine survive (m2).
2. **M1 (major):** the address spelled with dashes (`ip-203-0-113-7`, as reverse-DNS names write it) passes both passes. No
   first job prints one; hide the dashed and reversed forms before any job that resolves names.
3. **The setup block holds** read line by line; steps 3-5, 6's `.env` and 7's unit ran here, then one runner pass answered six
   jobs. m1: an auth failure erases the token file, and the token's renewal is not written. `image.yml` = the gate's build.
Fixtures: local bare repositories for both, documentation addresses, a container (no systemd running, no host, no token, no workflow run).

**For the owner, in plain words.** The runner runs only what is pushed to your repository, and it removed your VM's name,
address and provider from everything I tried, except an address written with dashes (`1-2-3-4`), as reverse-DNS names
write it. None of today's three jobs prints one, so you can run the setup; fix it before a job that looks up names. Quote
the values you fill in (a provider name with a space stops line 4). When the token expires, paste a new one with step 4's
two lines and restart the service.

## Findings

Read in this order: the brief, the branch (`lab/host/`, `.github/workflows/image.yml`, `docs/design/lab-host.md`, the
merged `lab/net-client/scrub.py`), then the build's status file. The firing's reading order put `LAB-HOST-BUILD.md` ahead
of the findings, against the brief's "read only after", so this review is not blind to its result section. The code was
reviewed from the branch, and every claim below was re-run, not taken from that file.

**Re-run.** `python3 lab/host/runner_test.py`: 13 tests, all ok (the build's result says 14 claims). Its 35 mutants
(`docs/queue/LAB-HOST-BUILD/mutate.py`): 35 killed. Comment budget ok. Python 3.13 here; the host's is 3.12 (**theory**: no
3.13-only call in the runner was found).

**The setup, run here as far as a container allows.** A `labrun` user was created with `docker` (step 3's line, verbatim).
Clones were made from local bare repositories standing in for wt-pacs (carrying the branch) and wt-pacs-lab (a README on
`main`). The clone, checkout and worktree ran with `sudo -u labrun` from a 0700 directory, so the open point of the
fix's review is closed. Steps 4 and 5 ran with the token on stdin: modes 0700 and 0600, owner `labrun`, helper set.
`deploy/.env` is ignored by git (`status` empty after step 6's write). `systemd-analyze verify` passes the unit. The
runner then ran as systemd would start it (`env -i HOME PATH USER LOGNAME SHELL` plus `/etc/wt-pacs-lab/env`, as
`labrun`) and answered these six jobs in one pass:

| job | answer |
| --- | --- |
| `kernel.sh` at 70a17c3b5 | ran; the six sysctls, then exit 127 (`ip` absent here; Ubuntu server has it) |
| a probe (below) at a branch commit | withheld: "a global address" (it printed the version-like `1.2.3.4`, m3) |
| the same probe without that line | committed; see M1 |
| a commit fetched on a branch, the branch then deleted at the remote | `{"refused": "commit: not in a branch of wt-pacs"}` |
| a commit reachable only from a tag | the same refusal; it stands for a fork's commit (an object present, on no branch) |
| `link.sh`, a symlink to `../../scripts/gate.sh` | ran `gate.sh` (n1) |

Every results commit: author and committer `lab-host <lab-host@invalid>`, dates `+0000`.

**Trust: who can make the host run code.** Only pushers to wt-pacs. No workflow on `main`, `claude/release-v0` or
`claude/lab-host` runs on `pull_request_target`, `issue_comment` or `workflow_run`, and none pushes. There is no
dependabot config, so no automated principal pushes a branch. The src clone's refspec is the default `refs/heads/*`. A job
cannot widen this: its id is checked before any path is built (`JOB_ID`), its script name has no `/`, its arguments come
after the script path, and its environment is `HOME`, `PATH`, `LAB_*` and `RESULTS`. `deploy.sh`'s commit argument is
checked only for form. It is resolved in the host's clone, which holds no fork objects, so it reaches only wt-pacs
commits, pruned ones included. Not checked: who the repository's collaborators are (API refused here).

**M1 (major): host values in other spellings.** The probe (`docs/queue/LAB-HOST-BUILD-REVIEW/probe.sh`), with made-up
values (public `203.0.113.7`, name `lab.example.net`, provider `excloud`), committed:
```
hostname=<host> fqdn=<host>
public=<addr> mapped=::ffff:<addr> port=<addr>:443 name=<name>
dashed=ip-203-0-113-7.provider-pool
provider-in-word=<provider>-region-1
private=10.1.2.3 mapped6=::ffff:<addr>
```
and the path `files/<name>/at-<addr>.txt`. Each dotted, mapped, upper-cased and embedded form was replaced. The dashed form
was not: the first pass matches dotted addresses only, and the second pass finds no global dotted address. Reverse-DNS names
carry the address dashed (`ip-a-b-c-d`, `a-b-c-d.<pool>`) or reversed (`d.c.b.a.in-addr.arpa`). Those come from `dig -x`,
`getent hosts <addr>`, `traceroute` and `mtr` without `-n`, and `ss -r`. `kernel.sh`, `health.sh` and `deploy.sh` print
none of them (read line by line), so this does not block the setup or the first jobs. Fix: add, for each `LAB_*_ADDR`, its
dashed form and its reversed dotted form to `hidden_values` as names (matched anywhere). Test it with this probe's line,
and mutate it.

**m1: the token file is erased by an authentication failure, and its renewal is not written.** Git sends `erase` to the
helper when a credential is rejected. `git credential-store --file f erase` emptied a one-line file here. So the first push
after the 90 days (or any 401) leaves `/etc/wt-pacs-lab/credentials` empty. The journal then shows "pass failed" each
minute and nothing more arrives. `token()` and `machine()` are read once, at start. The owner's block should end with the
renewal: step 4's `read … install` line, then `systemctl restart wt-pacs-lab` (so the second pass looks for the new token).
Or the helper could be one that ignores `erase`.

**m2: claims with no test.** The review's own mutants (`docs/queue/LAB-HOST-BUILD-REVIEW/mutate.py`, each alone, the test
run): 7 killed, 7 survive. Of the survivors:
* `answered` always false: every pass re-runs every job. The test runs one pass, so "a job is answered when its
  `results/<id>/` exists" is unchecked.
* `pull --rebase` without the fixed identity: a rebase would recommit as `labrun@<host>`. This path runs only when
  wt-pacs-lab moved under an unpushed result, and no test builds that case.
* `$RESULTS` symlinks followed, and the 1 MiB bound raised 100-fold: §2's "symbolic links skipped" and "1 MiB at most"
  are untested. A followed link to the token is still caught by the second pass.
* `nice` and `--kill-after` dropped; `worktree prune` at start dropped.
* `LAB_PRIVATE_ADDR` not hidden: equivalent on a real host, where `hostname -I` lists it too.

`branch -a` for `branch -r` is an equivalent mutant: the clone's one local branch is `main`, which is also on the remote.
The build's "with every check mutated" (page §8) is true of its own list, not of §2's claims.

**m3: page §3's "four-part version strings … are not addresses" is wrong.** `is_global` is true for `1.2.3.4` and
`2.40.3.1`. A result printing such a version is withheld (row 2 above). It fails closed, so expect false refusals, and say so.

**m4: two theory lines now sourced, from `github/docs` main, read 2026-12-08.**
* `workflow_dispatch`: "the 'Run workflow' button will be present if the workflow file exists on the default branch. Once a
  workflow has run at least once, you can dispatch it against any branch or tag via the GitHub API or GitHub CLI"
  (*Events that trigger workflows*). After its first push run, `image.yml` can be dispatched by `gh` before it reaches
  `main`.
* GHCR: "The easiest way to connect a repository to a container package is to publish the package from a workflow using
  `secrets.GITHUB_TOKEN`, as the repository that contains the workflow is linked automatically. Note that the
  `GITHUB_TOKEN` will not have permission to push the package if you have previously pushed a package to the same
  namespace, but have not connected the package to the repository" (*Working with the Container registry*). Also "When
  you first publish a package that is scoped to your personal account, the default visibility is private" (*Configuring a
  package's access control and visibility*), so the owner's step 3 is needed. If `wt-pacs-server` or `wt-pacs-web` was
  ever pushed by hand to `ghcr.io/dary-dc`, connect it to wt-pacs first (packages API refused here, not checked).

**image.yml against the gate's deploy job.** The steps up to and including the build are the same: checkout at the same
pin without credentials, `setup-node` at the same pin and 22.22.0, `fetch_xxh3.sh`, `COMPOSE_BAKE: "false"`,
`docker compose -f deploy/compose.yml build`. The gate's job is the same on `claude/release-v0`. The images get their names
from `compose.yml`'s `image:` keys, so the tags match `deploy.sh`'s. `packages: write` is on the job alone. With no
`BUILD_CA` the build secret is `/dev/null`, as in the gate.

**The setup block, line by line as `sudo bash setup.sh` on a fresh 24.04.** The packages are in this image's own
noble-updates indexes: `docker.io` 29.1.3, `docker-compose-v2` 2.40.3 (it has `!reset`, which `compose.host.yml` uses),
`iptables-persistent` 1.0.20, `certbot` 2.9.0. `[ … ] && FLAVOUR=` does not trip `set -e`, since the test is not the
last command of the list. certbot creates the renewal hook folders at start (`make_or_verify_needed_dirs`, its source read
here), so step 6's `ln -s` finds `deploy/`. Port 80 is free for renewals: `compose.yml` publishes 8765 and 443, not 80.
`renew.sh` exists at the build's commit. What could not run here: apt installs on a fresh host, `iptables-restore` and
Docker's rules, certbot (its Python stack is broken in this container), systemd running the unit, GitHub over HTTPS
as `labrun`.

**Nits.**
* n1: a symlink at `lab/host/<name>.sh` runs its target (row 6). The target is in the same commit, or is a host path, so
  no new principal gains a run. But the allowlist checks a name, not a file. Check the tree entry's mode (`100644` or
  `100755`) with `git ls-tree`.
* n2: a job whose worktree cannot be added after `running/<id>` is written raises `CalledProcessError`, which the loop
  catches. That job is then retried every pass, ahead of every later job. Crash recovery answers only a dead process.
* n3: `timed_out` is elapsed ≥ limit, not exit 124 or 137, so a job that ends on its own at its limit is reported timed out.
* n4: the placeholders hold the words `host`, `addr`, `name` and `provider`. A hostname or search domain that is one of
  these, or part of one, makes the second pass find it inside the placeholders, so every such result is withheld (fails
  closed). Strip the placeholders before the second pass.
* n5: lines 3-5 assign unquoted. A provider string with a space (DMI strings often have one) makes line 4 run a command
  and stops the script before it does anything. Quote the template's values.
* n6: `iptables-persistent` 1.0.20 declares no conflict with `ufw` (its apt record, read here). An image with ufw active
  would load ufw's rules beside step 2's. Stock images ship ufw inactive. A `ufw disable` line would settle it.
* n7: a results commit's date carries the host's zone offset (`+0000` on a stock image). `Environment=TZ=UTC` in the
  unit fixes it whatever the owner sets.
