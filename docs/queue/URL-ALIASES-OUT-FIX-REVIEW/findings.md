# URL-ALIASES-OUT-FIX-REVIEW: findings (2026-12-23)

Blind review of `claude/url-aliases-out` at `4c3a0a486` (PR 685, draft, base `claude/release-v0`) against
URL-ALIASES-OUT-FIX's brief and plan (`docs/queue-measure-2026-12-22.md`) and §Reviews. The reviewer wrote none of the work
(authors `U9qBAcpV`, `8s1JLDAq`, `pDZDBBvp`).

## Fixtures and limits

One cloud container without `wasm-pack`, so the whole gate was read from CI (GitHub's standard Linux runner), not run here.
Behaviour only: nothing is timed.

## Read and rerun

* **Nothing else changed** (measured): `git diff 4a03ea707 4c3a0a486` is `docs/lines/client.md` only, 2 lines: PR 685's line
  shortened, and the line for PRs #481, #483, #438, #393, #384, #387, #392 lost its descriptions. No entry dropped.
  The new wording is true: `?view=` is ignored (the earlier review's `crafted.mjs` arm), and "the gate where `wasm-pack` is"
  is no longer owed, since CI ran it.
* **B1 closed** (measured): `docs/lines/client.md` is 12 288 bytes at `4c3a0a486`; the gate's check is `n > 12288`
  (`scripts/gate.sh:89`), so it passes at the limit.
* **CI's whole gate green** (read): run 51204842719, `gate.yml`, push to `claude/release-url-aliases-out`, head
  `4c3a0a486b3b1e791ab59fcbb294cd4cbe49b80d`: jobs `gate` and `deploy` success, every step success; the one skipped step
  (`fetch_data.sh`) is skipped on the base's run 51121217708 too.
* **m1** left with a word in PR 685's body; the word checks out: `lab/window-strip/time.mjs` has no `?view=` at `4c3a0a486`
  (the earlier review's m1 was wrong on that file); `total-time/run.mjs` passes `a.view` on. Harmless: the viewer ignores it.
* **Against today's release** (measured): `claude/release-v0` moved to `2e57ee97a` (PR 644's three commits: `image.yml`,
  `deploy/push-image.sh` and its test, `deploy/README.md`, `docs/lines/release.md`, one `gate.sh` line). A trial
  `--no-ff` merge of `4c3a0a486` into it is clean; on the merged tree `comment_budget.sh` is ok, `deploy/push-image_test.sh`
  passes, and `client.md` stays 12 288 bytes.

## Release finding (not this change)

* **R1. `claude/release-v0`'s own gate is red at `2e57ee97a`** (read and measured): run 51208511734, job `gate`:
  `docs/lines/release.md is 12676 bytes, over 12 288`. The trial merge does not touch that file, so merging PR 685 neither
  causes nor fixes it, but the release and every branch merged with it stop there on CI until it is fixed.
  Rows appended (same-day rule): RELEASE-LINE-SIZE-FIX and its review.

## Verdict

No blocker. Ready to merge: `claude/url-aliases-out`, `4c3a0a486` (PR 685).
