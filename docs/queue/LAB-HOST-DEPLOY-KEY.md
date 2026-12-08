state: done
started: 2026-12-08 15:46 UTC
heartbeat: 2026-12-08 15:52 UTC
by: CoF6rRKd
outputs: claude/lab-host at ff953f53c (e2e91d139 runner and tests, 3f6d5f923 design page and line doc, ff953f53c key file name);
  branch lab-host/results created on origin at 2fdbde991 (an orphan, README only). No PR: RELEASE-V0-GATHER-2 merges the branch.
## Resume
Done. Next: LAB-HOST-DEPLOY-KEY-REVIEW (a session that is not CoF6rRKd).
## Result
* The runner (`lab/host/runner.py`) answers on wt-pacs's `lab-host/results`, pulled and pushed by an explicit refspec;
  the token's file, its reader and its leak check are gone (the second pass keeps `github_pat_` and `-----BEGIN`).
* Tests: 13 green (`python3 lab/host/runner_test.py`), one new: a pass changes no ref of wt-pacs but `lab-host/results`,
  and a results commit vouches for no job. Mutants killed: push to `main`, pull `main`, results on the jobs branch, the
  script check removed, the `github_pat_` check removed. Survived: the refspec as plain `HEAD`, equivalent in the setup's
  single-branch clone (the explicit refspec guards a checkout change only).
* Setup block (§6 step 4): GitHub's ed25519 line written to `labrun`'s known_hosts and checked against
  SHA256:+DiY3wvvV6TuJJhbpZisF/zLDA0zPMSvHdkr4UvCOqU (quoted from GitHub's docs source; the line's hash recomputed here,
  derived: matches); ssh config StrictHostKeyChecking yes, UpdateHostKeys no; the key made as labrun, printed, the block
  waits for Enter; the results branch cloned over SSH. `bash -n` passes; nothing run on a host (theory until then).
* Design page corrected in place: §1, §2, §3, §4 (the key's reach as a trade dated 12-08: every branch no ruleset protects;
  `main`'s ruleset *main*, active since 15:41 UTC, read through the API), §6, §8, §9 (a new row; two older rows annotated).
  The brief's "§5" is the page's §4 (Trust), where the credential lives.
* Gate: not whole. `--quick --no-browser` stops at its prerequisites (no WASM client built here). Run by hand: comment
  budget, links (0 unresolved), personal paths, the runner's and the scrub's tests: all green.
Fixtures and limits: local git repositories stand for GitHub; no host, no systemd, no real deploy key, no ruleset push tried.

For the owner, in plain words: the lab host no longer needs a second repository or a token you paste and renew. During
setup the host makes its own SSH key, prints one line, and waits; you add that line in wt-pacs's Settings, Deploy keys,
with write access ticked, and press Enter. The host then pushes its answers to one branch, `lab-host/results`, which
now exists. Before the first connection the block checks it is talking to GitHub, against GitHub's published key. The
cost: that key can push any branch of wt-pacs that no ruleset protects. Your ruleset on `main` (active since 15:41)
should stop it there, but GitHub's docs do not say so outright; it is theory until a push is tried. Nothing to decide now.
