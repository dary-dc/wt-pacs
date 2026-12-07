state: done
started: 2026-12-07 18:16 UTC
heartbeat: 2026-12-07 18:21 UTC
by: vmCsS3Np
outputs: this file (findings); claude/lab-host ec1ef54f5 (docs/lines/transport.md, the review noted); LAB-HOST-DESIGN-FIX and LAB-HOST-DESIGN-FIX-REVIEW appended to docs/queue-2026-12-05.md; nothing built
## Resume
Done 2026-12-07 18:21 UTC. Reviewed claude/lab-host at 53e293564 (docs/design/lab-host.md), blind: the author's status file read only after the findings.
Next: LAB-HOST-DESIGN-FIX closes B1 and B2 (and M1-M2, the nits as given); LAB-HOST-BUILD waits for its review.
## Result
1. **Two blockers.** B1: the design says the host's token cannot merge a pull request; GitHub's permissions table says it can
   (Contents: write carries the merge endpoint), so a stolen host can reach `main` through any ready pull request. B2: `kernel.sh`
   reports `uname -r`, which on a cloud image names the cloud, into a public branch.
2. **Fix proposed for B1** (theory): results go to a separate public repository, the token scoped to it alone; the host reads
   wt-pacs anonymously. The host then cannot write wt-pacs at all; the two rulesets and the Workflows question stop mattering to it.
3. **The setup block is not complete from a fresh host** (M2): no certificate or name, the deploy's `.env` missing from a fresh
   worktree, a root-owned clone the runner cannot use, an interactive package prompt, Docker's own rules saved into the boot rules.
4. **Sources**: every quote opened 2026-12-07 and found word for word (one page moved: the self-hosted warning now lives at
   *Secure use reference*). Two of the design's theory lines are now sourced: fork commits are served by the parent (so §2's
   reachability check is right and needed), and the docker group is root.
5. **For the owner, in plain words**: the pull runner is the right shape, and nothing in it lets a stranger's pull request
   run on your VM. But the key the VM holds is stronger than the page says: with it, whoever took over the VM could merge a
   pull request into `main` once one is marked ready. Giving the VM a key to a separate results repository only removes
   that. And one planned report would print your provider's name in public; the fix is one line. No decision is asked of you.

## Findings

Fixtures and scope: the page at 53e293564; `claude/release-v0` at its tip of 2026-12-07 for `deploy/` and `.github/workflows/`;
the repository's rulesets and open pull requests read through the API at about 18:40 UTC; sources opened 2026-12-07. Nothing run on
a host; every line marked theory is not tested.

**B1 (blocker), §4 "Not: open or merge a pull request (no Pull requests permission)" is wrong.** GitHub, *Permissions required
for fine-grained personal access tokens*, section "Repository permissions for \"Contents\"", lists among its write endpoints:
"`PUT /repos/{owner}/{repo}/pulls/{pull_number}/merge` | write", "`POST /repos/{owner}/{repo}/merges` | write" and
"`POST /repos/{owner}/{repo}/dispatches` | write". With ruleset 1 as designed ("The pull request doesn't necessarily have to be
approved, but it must be opened", *Available rules for rulesets*), whoever holds the host can push commits to the head branch of
any open, non-draft pull request into `main` (head branches are unprotected) and merge it. Today the risk is latent: the 15 open
pull requests into `main` are all drafts (API, 2026-12-07), and leaving draft needs the Pull requests permission; it opens the
day the V0 pull request is marked ready. A required approval does not close it for a one-person repository (an author cannot
approve their own pull request, and a bypass for the owner's role is the token's too: "A token has the same capabilities ... that
the owner of the token has", *Managing your personal access tokens*). **Proposed (theory)**: results pushed to a separate public
repository, the token's one repository; the host fetches wt-pacs anonymously (public, read-only). Then the host's credential
cannot write wt-pacs at all; §4's rulesets are no longer needed against the host (ruleset 1 remains the owner's choice for other
reasons), and the Workflows permission question is moot. Cost: cloud sessions read a second repository (public: the session's git
proxy usually serves public reads, not checked here). The fix row weighs this against a GitHub App or deploy key and picks one.

**B2 (blocker), §5 `kernel.sh` leaks the provider.** `uname -r` on a cloud image runs the cloud's kernel flavour, whose name is
the cloud's: Ubuntu's kernel variants page lists one configuration per cloud, each "Targeting the ... cloud" (ubuntu.com/kernel/
variants, opened 2026-12-07; the names are not repeated here). `lscpu`'s hypervisor vendor line and DMI strings can do the same.
§3's scrubber matches addresses and names only. Fix: report the upstream kernel version alone (`uname -r | cut -d- -f1`), no
hypervisor, DMI or CPU model line, and add the provider's name and the kernel flavour to `/etc/wt-pacs-lab/env`'s scrubbed list
(case-insensitive).

**M1, the token is readable by every job, and the scrubber does not look for it.** Jobs run as `labrun`, which owns
`/etc/wt-pacs-lab/token`; and "The docker group grants root-level privileges to the user" (docs.docker.com, *Linux post-installation
steps*), so a second user would not separate them. Jobs are trusted code, so this is accepted, but say it; and add the token's value
and the `github_pat_` prefix to the scrubber's second pass.

**M2, the setup block (§6) does not take a fresh host to a deploy.** (a) `deploy/README.md` §From an empty host needs a `DOMAIN`
whose A record is the host and a certificate in `TLS` (certbot, its renewal hook `deploy/renew.sh`, port 80 for HTTP-01); none is
in the block, and `LAB_NAME` is "if any" where the deploy needs it. (b) `deploy.sh` runs in a fresh worktree, where
`deploy/.env` does not exist: the deploy's variables (`PUBLISH_ADDR`, `WT_URL`, `TLS_DIR`, `STUDIES`, `SERIES`,
`EVERY_SERIES`) belong in a fixed file passed by `--env-file`, with a fixed `-p` project name. (c) `git clone` as root into
`/opt`: `labrun` cannot add worktrees to it, and git refuses a repository owned by another user unless `safe.directory` says
so (theory); clone as `labrun` into its home. (d) `apt-get install iptables-persistent` asks through debconf whether to save the
current rules (theory): `DEBIAN_FRONTEND=noninteractive`. (e) `netfilter-persistent save` runs after `docker.io` started its
daemon, so Docker's own chains and NAT rules are saved and restored at boot ahead of it (theory): write `/etc/iptables/rules.v4`
with the INPUT rules alone, or save before installing Docker. (f) The token in a here-string lands in shell history: `read -rs`.

**n1, §5's build time.** "its cargo cache warm" does not hold: in `gate.yml`'s deploy job `docker compose -f deploy/compose.yml
build` runs before the `actions/cache` step, inside Docker's build, which does not see it; the build is cold for cargo. The check
run of that job on `8494f57e6` spans 14:59:10 to 15:03:30 UTC on 2026-12-06 (4 min 20 s, the whole job, measured from its check
run); the 3 min 3 s step could not be re-read here (the proxy refuses the Actions jobs path).
**n2, the image workflow** must repeat the deploy job's preconditions: `bash client/decode/wasm/fetch_xxh3.sh` before the build and
`COMPOSE_BAKE: "false"`; `packages: write` on that job alone (both workflows today hold `contents: read`).
**n3, ports.** `compose.yml` publishes the plain page on `PUBLISH_ADDR:8765` too; published ports bypass INPUT, so only the
provider's firewall closes 8765: say so, or drop it in `DOCKER-USER`. The transport's ports follow UDP-PORT-REACH's outcome (UDP
443 under review).
**n4, ruleset 1** changes the owner's recorded way of merging into `main` (a pushed merge commit, `docs/lines/coordination.md`
§Resume 2026-12-04 item 3). With B1's fix it is no longer needed for the host; if kept, the owner merges by the pull request.

**Checked and holding.** The self-hosted warning, word for word ("self-hosted runners should almost never be used for public
repositories on GitHub, because any user can open pull requests against the repository and compromise the environment", now at
*Secure use reference*); both fine-grained token quotes; the three billing quotes; Docker's three quotes (ufw incompatible, traffic
"diverted before it goes through the ufw firewall settings", `DOCKER-USER` "A placeholder for user-defined rules ..."); the
ruleset quote. §2's fork theory is now sourced: "Commits pushed to any repository in a network can be accessible from other
repositories in that network, including the upstream repository" (*About permissions and visibility of forks*), so the
`git branch -r --contains` check is needed and sufficient once the runner fetches with `--prune` (a deleted branch's stale
remote ref would otherwise still vouch for a commit). The Workflows permission: the permissions table lists Workflows as the
additional permission for writing contents and refs, consistent with §4 (moot under B1's fix). Nothing in the design lets a fork's
pull request run on the host. The ruleset `protect main` is disabled, as the page says. The page writes no address, name or provider.
