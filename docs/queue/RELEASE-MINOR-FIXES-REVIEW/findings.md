# RELEASE-MINOR-FIXES-REVIEW: findings on PR 580

Blind review, 2026-12-21, of `claude/release-minor-fixes` at `22729b828` (six commits on `claude/release-v0` `0318beb2d`, its
tip, so no conflict) against RELEASE-MINOR-FIXES's brief in `docs/queue-release-fixes-2026-12-18.md`. Not merged.

## Blocker

**B1. The PR turns the gate red.** `docs/lines/release.md` is 12 498 bytes at `22729b828`, over the gate's 12 288
(`scripts/gate.sh` step "every line doc in docs/lines/ is at most 12 288 bytes"); it is 12 278 at `0318beb2d`, so the
three lines the PR adds to it push it over. CI's `gate` on `22729b828` failed there (Actions run 50818725061, job
156835574690: `GATE FAILED: bash -c over=0; for f in docs/lines/*.md ...`); `gate` on `0318beb2d` is green. Because the
gate stops at its first failure, nothing after that step ran in CI on this PR: not the client's unit tests and not
gate.yml's telemetry step, which runs the PR's new `telemetry-check.mjs` checks (`--kept 1` hide, `--who` cine step).
*Fix:* bring `docs/lines/release.md` under 12 288 bytes (by `docs/lines/README.md`'s rule, without dropping an open PR
or row) and read CI's `gate` green on the branch, the telemetry step included.

## Minor (none blocks)

**m1. The runs the result reports have no raw rows.** RELEASE-MINOR-FIXES's result reports `lab/visit-report/check.mjs`
"ok" against nginx 1.24, "dropping the pose fails 10 checks", and a widest line of 32 804 bytes, and the `--who` and
`--kept 1` browser checks with their mutants; none of this output is committed (`lab/visit-report/rows/` holds the
earlier runs, e.g. `check-1216-v0-3.txt`; `docs/queue/RELEASE-MINOR-FIXES/` holds only `gate.log`). Commit the output
there or say it was not kept.

## Checked, no finding

* Every change maps to one item of the brief; nothing else changed (9 files: `telemetry.js`, `telemetry.test.mjs`,
  `viewer.js`, `telemetry-check.mjs`, `lab/visit-report/check.mjs`, the ADR's `steps` row, `defaults.md`, two line docs).
* SCROLL-REPORT-REVIEW m1 (the cap): the node test passes; re-mutated here, each fails it: `leave()` a no-op (fails the
  cine test), the cap no longer dropping `last`, the cap compared with `>`. `MOST_STEPS` exported for the test only.
* m3 (cine closing a step): fixed in `viewer.js` (`visit.steps.leave()` before `view.play`, the only `play(` call in
  `client/`); the ADR §8 `steps` row says so. The node test fails with `leave()` a no-op (above).
* m4: `check.mjs` kept (run by `lab/visit-report/mut-page.sh`), at `SCHEMA` and `MOST_BYTES` from the page; `SCHEMA + 1`
  is 5, outside the receiver's `[1-4]` (`deploy/nginx/wt-pacs.conf.template:18`); `2 * MOST_BYTES + 64` = 32 832.
* REPORTS-BY-CHOICE-REVIEW m2 (label) and m3 (`defaults.md`: `telemetry.js:16` is `byAddress`, `viewer.js:381-386` the
  address's branch, `:485` the 1 000 ms poll) resolve on the branch.
* `docs/lines/transport.md`: the sitting's three pointers exist on `claude/work-ledger`.
* Comment budget ok; `scripts/check_links.py` 3 unresolved, the same 3 on `0318beb2d` (this container; CI green there).
* `client/viewer/*.test.mjs` pass (25).

## Not run here

The browser checks (`telemetry-check.mjs`, `lab/visit-report/check.mjs`) need the built servers and nginx: not re-run;
CI's telemetry step is their check once B1 is fixed. `scripts/gate.sh` stops in this container at the WASM prerequisite,
as it did for the row.

Fixtures: none of this review's own beyond node's unit tests; the PR's are the contract's grey 16-bit series (3 and 24
frames), headless Chromium, loopback, nothing timed.
