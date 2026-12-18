# REPORTS-BY-CHOICE-REVIEW: findings on PR 572 (`claude/reports-by-choice` a8e6d3f94)

Blind review, 2026-12-18, against REPORTS-BY-CHOICE's brief in `docs/queue-deploy-2026-12-18.md` and that file's §How these rows land.
No blocker. Merged into `claude/release-v0` `--no-ff` at `f21afa5b1` (base `ce2fbcf35`, the tip: no conflict, the merged tree is the PR's).

## The brief, item by item (checked here)

1. Kept unless `VISIT_REPORTS=0`: `compose.yml` defaults to `1`, the entrypoint keeps on unset, empty or `1`, keeps none at `0`,
   stops on any other value with its name. `deploy/entrypoint_test.sh` passes; mutants caught here: `""|1)` to `1)` (unset, empty
   fail), the refusal turned into "keep none" (both refusal checks fail).
2. The list offers its box only on a 204, asked after `extras` shows and beside `draw`, not before it: the list is not delayed.
3. `?telemetry=1` where none are kept: the panel shows, the bar's box only after a 204, any other answer `sending(false, "address")`;
   before the answer the visit still sends on a hide (`visit.sending` stays true until then), as §8 asks.
4. No trim, rotation or copy; the crontab line is gone; the README's worst case (about 71 MB a day, derived) is the one it already gave.
* Lab and checks written out off: `lab/host/deploy.sh` exports `VISIT_REPORTS=0` (runner_test passes; the export removed fails it);
  CI's four page checks set it to 0. `lab/visit-report/check.mjs` runs its own nginx with or without the receiver, not the
  entrypoint, so the default does not reach it; `deploy/check_equivalence.sh` compares the image's files to the tree, not the setting.
* Rules out held: no change to a report's contents, the question's words, the receiver's limits or the server's telemetry.

## Run here

`client/viewer/series-check.mjs` (which runs `telemetry-check.mjs` against `dev-server.py` with and without `--visit-reports`):
exit 0, 10 telemetry checks ok. Mutants caught here: the bar's box shown for any `by` ("and no box claims it sends" fails);
the list's box shown whatever the answer ("the list offers no telemetry" fails).
Fixtures: the grey 16-bit contract frame in 3 and 5 frame series; one headless Chromium, one container; nothing timed.
Not run here: the full gate (it stops at its prerequisites, no WASM client build in this container: `gate.log`), and the CI step
against the web image (no Docker daemon). Both are read from the push's CI run on `claude/release-v0`.

## Minor (none blocks)

* m1: nothing tests that a hide before the host's answer still sends (`?telemetry=1` on a keeping host, hidden at once).
* m2: `lab/visit-report/check.mjs`'s line "a host without VISIT_REPORTS answers 404" now reads against the new default; it means
  the receiver left out (`VISIT_REPORTS=0`).
* m3: `docs/defaults.md`'s `?telemetry` row, edited here, still points at `viewer.js:392` and `:505`, lines that no longer hold it
  (stale before this PR).
