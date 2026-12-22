# IMAGE-PUSH-RETRY-REVIEW: findings (2026-12-22, blind)

Reviewed: `claude/image-push-retry` at `5a67c7180` (draft PR 644 into `claude/release-v0`, base `524e57ed0`), against its
brief and plan. Six files: `deploy/push-image.sh` (new), `deploy/push-image_test.sh` (new), `image.yml` (both push loops
call the script; `fail-fast: false`), `scripts/gate.sh` (one line), `deploy/README.md` (one paragraph), `docs/lines/release.md`.

## Verdict

**ready to merge: claude/image-push-retry, 5a67c7180.** No blocker. m1 is a wrong count in the README's paragraph; it
changes no code and its fix row (IMAGE-PUSH-RETRY-FIX) does not hold the merge.

## Checks

* **Cause (measured, from the Actions API and the job logs, read 2026-12-22 21:40 UTC).** Every `image.yml` run ending
  `failure` since 2026-12-16 (8: 524e57ed0, 55da266aa, 822bfd511, 512e51ccb, cd94c6891, b6b19c4e4, 18c8bbb6f, aae9b7485)
  failed one image job at a push step, its log ending `unknown blob` then `##[error]Process completed with exit code 1.`
  (4 at the prod push, 4 at the dev push). Two runs were rerun by hand: 49796100354 (attempt 1 `unknown blob` at its
  push, attempt 2 passed) and 49898471930 (attempt 1 failed at the build on Docker Hub's token fetch, attempt 2
  `unknown blob` at the amd64 prod push, attempt 3 passed). The author's cause stands: a registry refusal that passes.
* **A push that always fails ends red (the brief).** The script's last `docker push` is its exit status under `set -eu`;
  the test's third case (stub refuses every push) exits 1 after four pushes. Re-checked in the step's own shell
  (`bash --noprofile --norc -eo pipefail`, GitHub's default for `run:`) with a stub docker that always refuses: the loop
  stops at the first image after 4 tries and the step exits 1. The manifest job `needs` both image jobs, so it is skipped
  and the run is red.
* **Test and mutants (redone).** `sh deploy/push-image_test.sh`: 3 ok, exit 0. Seven mutants: no retry, three tries, five
  tries, the lasting refusal swallowed (`|| true`), no tag, no pause: each killed. `set -eu` → `set -u` survives (n1).
* **Nothing outside the brief.** No new permission, secret or action; `timeout-minutes: 30` holds (runs take 5-7 min;
  the worst retry adds about 100 s of pauses per image). `comment_budget.sh`: ok.
* **Simpler form looked for.** An inline retry loop in each of the two `run:` blocks would drop the script but duplicate
  the loop and leave it untested; the script is the simpler of the two. Docker has no client-side push-retry setting.
* **Dev server by its recipe.** `cargo check --locked -p series-server --features "telemetry lab-levers lab-classify
  lab-frame-cache"` on this tree: passes, one deprecation warning, as the author reports.
* **Not run here:** the full gate (stops at its prerequisite, no `wasm-pack` in this container; log in `gate.log`), docker
  builds (no daemon), arm64. `gate.yml` does not run on pull requests into `claude/release-v0`, so no CI gate has run on
  `5a67c7180`; the gate's first run on this change is the push to `claude/release-v0` at the merge.

## Findings

* **m1 (minor, docs).** `deploy/README.md` §Dev and prod images says "of `image.yml`'s 40 runs from 2026-12-16 to 12-22,
  8 failed at a push, every one so ... and the one run tried again by hand failed so on its second attempt and passed on
  its third". Measured: 53 runs were created from 2026-12-16 02:55 to 12-22 17:19 UTC (8 ended failed, all so), and two
  runs were tried again by hand (above), both passing at the same commit. Correct the counts in place.
* **n1 (nit).** `set -e` is not exercised: without it a failed `docker tag` would go on to four refused pushes and still
  end red. Nothing to do.
