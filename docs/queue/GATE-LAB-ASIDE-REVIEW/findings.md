# GATE-LAB-ASIDE-REVIEW: findings on `claude/gate-lab-aside` 3e1ccc0fc (PR 676)

Blind (the work's `by:` is another session). Read: `git diff 524e57ed0 3e1ccc0fc` (gate.sh, gate-parts.sh and its test,
gate.yml, perf-nightly.yml, README, release line doc) against the brief and `docs/queue/GATE-LAB-ASIDE/page.md`.
Fixture: this 4-core cloud container, 2026-12-22 22:45 to 23:30 UTC; no ingest/tools.sh build, no WASM client, no CI run
of the new workflow (none fires on this branch).

## What holds (measured here)

* Every command the old gate ran is in the new one exactly once: the sorted `run ...` lines of both files differ only by
  `run 1 bash scripts/gate-parts_test.sh`. Steps renamed: the old `lab:` steps holding the scrub, runner and agent tests
  and the four deploy tests are now `guard:` and `deploy:` steps inside `if part product`.
* The guards the brief names (the three absence checks, the four deploy tests, the scrub/runner/agent host-name guards)
  are all inside `if part product` (gate.sh lines 279-288, 329-345), and the product part runs in every CI run.
* `scripts/gate.sh` with no flag runs all three parts (`parts=product,lab,native`).
* `scripts/gate-parts_test.sh` green; four new mutants of `gate-parts.sh` (deploy dropped from lab, server dropped from
  native, the unknown-base fallback to product alone, native never added) each fail it.
* perf-nightly.yml loses only its `schedule:`; `workflow_dispatch` and the label trigger stay.

## B1 (blocker): the native part's path set misses data its tests read

The brief: the native client's tests run "when `client/native/` or its dependencies change". The native tests read,
besides code: `client/contract/` (decode.rs:191, golden AV1 payloads; window.mjs:18), `fixtures/us_cine_smoke/`
(transport.rs:203), `lab/fixtures/window_grey16/` (view.rs:297, window.mjs:199), `lab/scripts/gen_frame_pnm.py` and
`lab/av1/requirements.txt` (cells.mjs:21-33, numpy for native.mjs). `gate-parts.sh` on a commit touching each prints
`["product","lab"]`: native not run. *Measured*: with one byte of `fixtures/us_cine_smoke/us_cine_smoke.sbnd` changed,
`cargo test -p native-client` goes from 16 passed to a hang in
`transport::tests::an_unknown_alpn_is_refused_in_the_handshake` (60 s timeout, exit 124; `native-fixture-mutant.log`),
a change CI would now pass green. Fix: add those paths to `native` (and test each); simpler still, derive nothing new.

## B2 (blocker): a cancelled push hides its lab and native changes from every later run

gate.yml keeps `concurrency: {group: gate-${{ github.ref }}, cancel-in-progress: true}` and now diffs a push against
`github.event.before`. GitHub's workflow syntax (quoted verbatim): "To also cancel any currently running job or workflow
in the same concurrency group, specify `cancel-in-progress: true`." So: push A changes `server/` (lab and native due),
push B a minute later changes only `docs/`; A's run is cancelled, B's diff is A..B, B runs the product part alone, and
the server change never meets the native or lab tests on that branch. The workers push after every step, so this is the
common case on `claude/release-*` (PRs into the release run no gate). *Derived* from the workflow text, not run in CI.
Before this change B's run was the whole gate, so nothing escaped. Options, simplest first: (a) cancel in progress only
for `pull_request` runs (`cancel-in-progress: ${{ github.event_name == 'pull_request' }}`), whose diff is against the
PR's base and so loses nothing; (b) diff a push against the last commit whose gate run succeeded (needs `actions: read`).

## Minors

* m1: README step 5 reads "--parts product the lab tools' and the native client's": a verb is missing (skips).
* m2: the lab and native jobs each pay the whole setup (toolchain, apt, Playwright, ingest/tools.sh, the client builds);
  the page's minutes count steps only, so a push that runs all three parts costs more runner time than before. Say so
  on the page, or skip the setup a part does not use.
* m3: a red lab or native job on one push is followed by a green tip after a docs-only push; the branch's last run no
  longer says the branch is whole. Name it on the page (no change asked).

## Verdict

Two blockers; not ready to merge. Fix row GATE-LAB-ASIDE-FIX and its review appended to `docs/queue-measure-2026-12-22.md`.

For the owner: the split itself is sound — nothing that guards the product left the every-time gate, and every old
check still runs somewhere. But two holes let a native or lab check skip a change it needs: some test data the native
client reads is not on its list, and a quick second push cancels the first one's run and then looks only at its own
change. Both are small fixes in one file each.
