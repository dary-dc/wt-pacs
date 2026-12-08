state: done
started: 2026-12-08 16:16 UTC
heartbeat: 2026-12-08 16:19 UTC
by: jHQegyXR
outputs: findings here; claude/lab-host 89ec710c3 (docs/lines/transport.md only, over the reviewed ff953f53c). No PR, nothing merged.
## Resume
Done. Next by Amendment 27: VM-SETUP (local, the coordinator's) and RELEASE-V0-GATHER-2; their need "LAB-HOST-DEPLOY-KEY-REVIEW
done, no blocker open" is met. The gather merges claude/lab-host at 89ec710c3, which differs from the read ff953f53c only in
docs/lines/transport.md.
## Result
Read blind (the author's status file opened after the findings): claude/lab-host e2e91d139^..ff953f53c, i.e. lab/host/runner.py,
lab/host/runner_test.py, docs/design/lab-host.md, docs/lines/transport.md, against the row's brief. **No blocker.**

Checked:
* Tests: python3 lab/host/runner_test.py, 13 green (5.1 s). Comment budget ok. Gate not run whole (as the author: the gather runs it).
* Mutants (the review's own, runner.py): push to main, killed; answer written at lab/host/ instead of results/<id>, killed;
  pull main, killed; key-block check removed, killed; token-prefix check removed, killed; push --all, survived, equivalent
  (the setup's results clone is single-branch, so it holds that branch alone).
* GitHub's host key: the docs page *GitHub's SSH key fingerprints*, fetched 2026-12-08 16:2x UTC, quoted: "SHA256:+DiY3wvvV6TuJJhbpZisF/zLDA0zPMSvHdkr4UvCOqU"
  and "github.com ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIOMqqnkVzrm0SdG6UOoqKLsabgH5C9okWi0dh2l9GKJl"; the line's SHA-256
  recomputed here, matches (derived). Same values as §4 and §6 step 4.
* §6 step 4 run as root on an Ubuntu container with a throwaway labrun (useradd as step 3): the block's check passes; .ssh 0700,
  config 0600, the key 0600, all labrun's; ssh -G github.com as labrun reads identityfile ~/.ssh/lab-host,
  stricthostkeychecking true, updatehostkeys false (measured). The SSH clone and push to GitHub not tried (no host, no key on GitHub).
* main's ruleset, read through the API: "main", active, ~DEFAULT_BRANCH, rules deletion, non_fast_forward, update, bypass the
  admin repository role only, as §4 says. *Creating rulesets for a repository* as rendered for github.com names no deploy key at
  all, consistent with §4's reading; whether the key is refused stays **theory** until a push is tried, as §4 labels it.
* No stale token, second-repository or credential-file reference left in lab/host, .github, deploy or the page outside §9.

Findings:
* m1 (minor): the second pass refuses "-----BEGIN" but not the key's body: the generated key's base64 lines without their
  armour give leak() == None (measured on a key made by step 4). Only a script that strips the lines does this, and its writer
  can push anyway; but the result is public, so a leaked key would let anyone write. Cheap guard: refuse "b3BlbnNzaC1rZXktdjE"
  (base64 of "openssh-key-v1", the start of every OpenSSH private key body). Fits LAB-HOST-SCRUB-DASHED, which changes the scrub.
* n1: runner_test.py lab_with's docstring names `orphan`; its parameter `extra_branch` is unused.
* n2: runner_test.py:60 runs to about 150 columns; its neighbours wrap at 120.

Fixtures and limits: local git repositories stand for GitHub; one Ubuntu container stands for the fresh host (no systemd, no Docker,
no network to GitHub over SSH); no ruleset push tried.

For the owner, in plain words: the change that swaps the token for a key the host makes itself is sound. I re-ran the tests,
broke the code on purpose six ways (five caught, the sixth changes nothing in practice), checked GitHub's published key against
the one the setup pins, and ran the key-making step on a fresh Ubuntu machine: it works and sets the right permissions. One small
gap: the scrubber stops a private key printed whole, but not its middle lines printed alone; it only matters if a job script
does that on purpose, and a one-line check would close it. Nothing to decide; the host's setup can go ahead.
