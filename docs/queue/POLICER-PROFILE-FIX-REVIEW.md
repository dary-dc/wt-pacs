state: done
started: 2026-12-23 07:51 UTC
heartbeat: 2026-12-23 08:02 UTC
by: 31RLSDPn
outputs: claude/policer-profile-fix-review f937feb13 (review workflow only, no PR); findings docs/queue/POLICER-PROFILE-FIX-REVIEW/findings.md

## Plan

Decides: whether `claude/policer-profile-fix` 77b6ff286 (PR 722) is ready to merge into `claude/h2-arm-build`.
Checked by: the diff read against the brief and POLICER-BUNDLES-REVIEW B1 (per-datagram decisions, G32 in part); no tc here, so
the claims rerun and the mutants redone on a runner from `claude/policer-profile-fix-review` (its own workflow, push to that
branch only): the test on the fix, the two mutants, plus three of the reviewer's (burst 64kb, no drop on exceed, the
hit-count check removed by a bundle-counting read); the run's rows read; docs' numbers against the rows; simpler form looked for.
Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-23 07:56 UTC: 2026-12-23 07:56 UTC: run 51280473315 on 6d07b5df4: test PASS, the fix's 2 mutants killed at their lines, burst-64kb killed by the arguments' check; f937feb13 pushed (burst mutant past the args check, exceed-pass); next: read its run, then findings.md
2026-12-23 07:53 UTC: 2026-12-23 07:53 UTC: claude/policer-profile-fix-review 6d07b5df4 pushed (workflow policer-profile-review.yml: test, the fix's 2 mutants, burst-64kb, exceed-pass, no-mtu); next: read its run: gh api 'repos/dary-dc/wt-pacs/actions/runs?branch=claude/policer-profile-fix-review'; then findings.md in the ledger
2026-12-23 07:51 UTC: claimed. Next: the brief.

## Result

Done. No blocker: ready to merge: claude/policer-profile-fix, 77b6ff286 (PR 722, into `claude/h2-arm-build`); not merged, as the brief says.
B1 closed: the police judges each datagram (matchall rule hits 330 for 330) and a send larger than the bucket arrives in part (32 → 26, 32 768 ÷ 1 242 derived).
**Measured**, rerun on a GitHub runner from `claude/policer-profile-fix-review` f937feb13 (run 51281031109, kernel 7.0.0-1018-aws, iproute2 6.1.0): sends of 3/7/24/32 datagrams of 1 200 B, bucket full, 5 trials: 3/7/24/26 every trial, the fix's run's numbers on another kernel build; the profile's other checks pass.
Mutants: the fix's two redone and killed at their lines (old queue below netem: 2 of every send; clsact police: 21 decisions); the reviewer's burst 64kb killed by the arguments' check and, past it, by the new check (32 whole); no drop on exceed killed (200 of 200). `mtu 64kb` dropped passes the policer's checks: harmless, needed only by the bundle mutant.
Nothing outside the brief changed; no simpler form found (a tbf above netem still queues).
Minors (none blocks): m1 `lab-host.md` §10's pointer to `h3-fetch.md` names a section that is on `claude/policer-bundles-doc`, not on the target branch yet; m2 the kernel/tc versions quoted are in the run's log, not the committed rows. Details and outputs: `docs/queue/POLICER-PROFILE-FIX-REVIEW/findings.md`, `run-51281031109/`.
Fixtures and limits: a runner's veth and kernel, not the lab host; a model of a policer, no provider's. Line doc untouched: it lives on the fix's branch, which a review does not push to.
In plain words: the fix makes the lab host's "strict limiter" setting check every packet against its allowance as it arrives, as real network limiters do. I re-ran its test on a fresh GitHub machine and got the same results, and broke the setting on purpose five ways: the test caught each break that matters. It is ready to merge.
Owner: merge PR 722 when you choose, then reinstall `lab/host/egress-profile` on the lab host before any `policer-10` run there.
