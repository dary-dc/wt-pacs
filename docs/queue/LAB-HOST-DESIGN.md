state: done
started: 2026-12-07 16:16 UTC
heartbeat: 2026-12-07 16:20 UTC
by: gonsZkmN
outputs: claude/lab-host 53e293564 (from claude/release-v0 77ee2a51e): docs/design/lab-host.md, docs/lines/transport.md §In flight; no PR (design for review); nothing built or deployed
## Resume
Done 2026-12-07 16:20 UTC. Nothing to resume. Next: LAB-HOST-DESIGN-REVIEW (blind).

## Result

**The design** (`docs/design/lab-host.md`, eight sections): a pull runner on the host (systemd, user `labrun`) fetches the branch
`lab-host/jobs` every 60 s; a job is one JSON file naming a commit, a script under `lab/host/`, arguments and a timeout; one at a time,
`nice 10`, `timeout`, a fresh worktree; results on `lab-host/results`, never `main`; every result scrubbed of the host's addresses,
name and key blocks, and refused if a second pass finds one. Images built by a workflow on GitHub's machines and pushed to the
repository's container registry; the host pulls. First jobs: `deploy.sh`, `health.sh`, `kernel.sh` (reads only). The owner's setup
block (Docker, iptables not ufw, the runner as a service, the token) and the provider firewall in words.
**Found**: the repository's ruleset *protect main* exists with enforcement **disabled** (API, 2026-12-07); the design asks for it on,
pull request required and no bypass, plus no deletions or force pushes on every branch. The image build took 3 min 3 s in the gate's
deploy job (one run, 2026-12-06, cache warm, *measured* by step timestamps). Actions and the container registry cost nothing for a
public repository (*source*, quoted).
**Open for the review** (each marked theory in the page): a fork's commit served by hash (the runner checks reachability from a
fetched branch); whether a token inherits its user's ruleset bypass; the Workflows permission (third-party reports only; GitHub's
changelog page was rate-limited here); whether 1 GB runs the two servers with the release's series.
**Not run**: the gate (documents only; `scripts/check_links.py` 0 unresolved). *Fixtures and limits*: none measured on the host;
every claim through it is bounded by its ~50 Mbit/s uplink, one vCPU, one region.

**For the owner, in plain words.** Cloud sessions cannot reach your VM directly, so the VM asks GitHub for work instead: a session
writes a small "job" file on a dedicated branch, the VM picks it up within a minute, runs only an approved script from this
repository, and pushes the output back on another branch after removing its address. Nothing new is opened on the VM for this.
The images are built on GitHub's free machines, because 1 GB is too small to build them. The one real risk: anyone who can push to
this repository can run code on the VM, and the VM's token could push branches. That is acceptable only if `main` is protected,
and right now your "protect main" rule is switched off. The design asks you to turn it on (pull requests required, no bypass) and to
forbid branch deletion and force pushes. Your decision: the token versus that cost (merges into `main` then go through the PR's merge).
