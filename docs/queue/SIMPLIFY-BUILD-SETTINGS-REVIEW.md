state: blocked
started: 2026-12-02 11:06 UTC
heartbeat: 2026-12-02 11:41 UTC
by: FTocJ9fh
outputs: findings in PR 461 body; merged tree claude/simplify-build-settings-merged-2 e58d02492 (merge 45c89097a + minors) on claude/eval-release 771e18524, NOT pushed to claude/eval-release; rows, gate log, mutant log in docs/queue/SIMPLIFY-BUILD-SETTINGS-REVIEW/
## Resume
Review done, no blocker. Only the merge is left. This session's permission check refused the push to claude/eval-release
(a classifier denial, not a git error), so the row is blocked on it. To finish, from any checkout:
  git fetch origin
  git merge-base --is-ancestor origin/claude/eval-release origin/claude/simplify-build-settings-merged-2 \
    && git push origin origin/claude/simplify-build-settings-merged-2:refs/heads/claude/eval-release
  then close PR 461 with a comment naming e58d02492, and set this file to done.
If claude/eval-release has moved past 771e18524: merge it into claude/simplify-build-settings-merged-2 (--no-ff), run
scripts/gate.sh, then push as above. PR 461's conflicts are already resolved on that branch.
## Result
* PR 461 (`simplify-fable.md` §6.2 C3-C5) reviewed blind: no blocker. Departure 1 (`refuseWebCodecs` kept) is right:
  README §Demo uses it. Departure 2 (`adopt()` arms `watch()`) is right and is the only change to the default path.
  Every other removal leaves the default path as it was (read from the code).
* Merged onto the release (771e18524): 11 files conflicted with PR 458 and 453. Each conflict was two removals on one
  line, and both were kept. All 8 mutants were re-run on the merged tree and killed, `adopt()` without `watch()`
  included: 3 survival clauses fail on both clients (measured).
* Timed on the merged tree against 32a70edcf: 20 ABBA rounds with an A/A arm. No slowdown: every B/A upper bound
  is 1.035 or less, and the A/A arm swings as much (measured). Fixtures: 200 x one 160x160 16-bit HTJ2K frame,
  loopback, headless Chromium on SwiftShader, one 4-vCPU container; no DBT, AV1, link, Firefox or phone.
* Gate on e58d02492: every step OK except the decoders' Docker rebuild (Docker Hub 429, three times). That step's
  inputs are unchanged from 771e18524, where it passed; the 3 absence checks after it were run by hand: OK.
  demo-check.mjs was not run (no fetched demo series here).
* Minors fixed: the gate's depth-cut label; `design.html`'s open settings. Noted only: `lab/av1/delivery` rigs still
  pass the removed settings outside the levers' refusal; the overlay says "WebCodecs refused" for a frame over 10 bits
  that WebCodecs never saw.
* NOT merged: this session was refused the push to claude/eval-release (command in Resume).
* In plain words: the PR removes old experiment switches. The normal path is unchanged, except for one real bug fix:
  a reconnect is now watched for silence. Combined with the cache that landed meanwhile and timed against the current
  release, it is not slower. It only waits for someone to push the merge. Owner decision: none; the push needs a
  session allowed to write claude/eval-release.
