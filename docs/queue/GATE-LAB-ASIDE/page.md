# The gate in parts: what runs when, its minutes, and its guards

Branch `claude/gate-lab-aside` from `claude/release-v0` `524e57ed0`, 2026-12-22. The brief's plan, done as written.

## What runs when

| | before | after |
| --- | --- | --- |
| `scripts/gate.sh` by hand | every step | every step (`--parts product,lab,native` is the default) |
| CI `gate` job, every push to `main`, `claude/release-*` and the listed branches, every PR into them | every step, one job | `gate (product)` always; `gate (lab)` and `gate (native)` as their own jobs only when `scripts/gate-parts.sh` finds a path they use in the diff (against the PR's base or the push's `before`; all three when that commit is unknown, as on a new branch) |
| `perf-nightly` | 02:23 UTC daily, plus by hand and the `perf` label | by hand and the `perf` label; no schedule |

Kept in the product part, so in every gate run: the three absence checks (`check_lab_absent.sh`, both
`check_telemetry_absent.sh`), the four deploy tests (`server_start_test.sh`, `renew_test.sh`, `deploy_test.sh`,
`host-setup_test.sh`), and the host-name guards (`lab/net-client/scrub_test.py`, `lab/host/runner_test.py`,
`deploy/agent_test.py`), these last two lifted out of the `lab:` steps they sat in. 101 `run` calls product, 35 lab,
5 native; the multiset of `run` and `skip` lines is the old file's exactly (checked by diffing the sorted lines).

Paths (`scripts/gate-parts.sh`): lab on `lab/ server/ client/ common/ deploy/ patched/ patches/ fixtures/ scripts/`,
`ingest/requirements.txt`, `Cargo.{toml,lock}`, `gate.yml`, `image.yml` (each found by what the lab steps import, build
or read); native on `client/native/ client/paint/ common/ server/ lab/cc-classify/ patched/ patches/`, `ingest/tools.sh`,
`scripts/gate.sh`, `Cargo.{toml,lock}`, `gate.yml` (its crate's path dependencies, its painter checks, its decode build).
A change only under `docs/`, `carrier/`, `tools/`, `ingest/` (but its requirements and `tools.sh`) or `README.md` runs
the product part alone.

## Minutes

*Measured* (by COMPLEXITY-BUILD, gate run 50850980975, job 156947635466, `aa8e4958e`, 2026-12-21, ubuntu-24.04, caches
warm; the job's step times read here by `gh api`): job 1107 s, of it 934 s `gate.sh` and 165 s setup, Go's 10 s.
Each of its 133 `run` calls attributed to its part now ([`gate-steps-by-part.tsv`](gate-steps-by-part.tsv)):
**product 766 s, lab 99 s, native 68 s.**

*Derived*, not timed: the product job about 1107 − 99 − 68 − 10 = 930 s, plus the `parts` job before it (a full-depth
checkout, 13 s in the job above, and a runner's start). The lab and native jobs, when they run, each pay the setup
(~165 s) beside the product job, not after it. The cargo cache is saved by the product job alone and restored by the
others, so a shorter part cannot save a cache that lacks the product's builds; how long the lab part's lab-feature
builds take from that cache on a runner is not measured. No CI run of the new workflow: `gate.yml` fires on pushes to
`claude/release-*` and `main` only, not this branch; the first run after the merge is the check.

*Measured* in this container (4 cores, warm `target/`; times between parts are not comparable to a runner's):
`--parts lab` green in 215 s, two skips by name (pydicom; the namespace test without root's netem)
([`lab-part.log`](lab-part.log)); `--parts native` green in 13 s, three skips by name (no `ingest/.build`, no lavapipe)
([`native-part.log`](native-part.log)). `--parts product` stops at its prerequisites here (no WASM client: wasm-pack is
not installed, and a worker installs nothing), so the product part's run is CI's.

## Mutants

Each guard kept in the product part, its code broken by hand, its test run (*measured*,
[`guard-mutants.tsv`](guard-mutants.tsv)): 8 of 8 caught, each green unmutated —
the scrub left out of `scrub.py`; `runner.py`'s second pass made to pass anything; `agent.py` answering unscrubbed; `deploy.sh`
deploying any commit; `renew.sh` installing the key world-readable; `server-start.sh` without its restart timeout;
`host-setup.sh` without its compose check; `lab/cc-classify` added to the default workspace (`check_lab_absent.sh`).
The two telemetry absence checks are unchanged in place and not mutated here (the client's needs the WASM client).

`scripts/gate-parts_test.sh` (in the product part): 23 cases, each path set's entries for `server/`, `client/`, `deploy/`,
`ingest/tools.sh`, `ingest/requirements.txt` and `scripts/gate.sh` removed in turn, the unknown-base fallback removed, the
diff made against nothing: 8 of 8 caught.

## Limits

One runner gate's step times; the 27 red gates of 12-16 to 12-22 (none stopped on a `lab:` step) are COMPLEXITY-DEFENCE's
count, and a gate stops at its first failure, so a later lab step's catch could be masked there. A broken lab tool now
turns `gate (lab)` red and the workflow run red, `gate (product)` green.

## 2026-12-22: the review's fixes (GATE-LAB-ASIDE-FIX, `63a540e0b` and `b2a2d6637`)

**B1, the native part's data.** `native` now also matches `client/contract/`, `fixtures/`, `lab/fixtures/window_grey16/`,
`lab/scripts/gen_frame_pnm.py` and `lab/av1/requirements.txt`, one `gate-parts_test.sh` case each. *Measured*: the five
cases fail on `3e1ccc0fc` ([`b1-tests-on-3e1ccc0fc.txt`](../GATE-LAB-ASIDE-FIX/b1-tests-on-3e1ccc0fc.txt)) and pass
after; each of the five entries removed in turn, one case fails (5 of 5 caught).

**B2, a push run cancelled or replaced.** GitHub's workflow syntax (quoted verbatim, read 2026-12-22): "you can specify
`cancel-in-progress` as an expression with any of the allowed expression contexts"; "The expression can only use
github, inputs and vars contexts." So option (a) is allowed and is in: `cancel-in-progress: ${{ github.event_name ==
'pull_request' }}`. It alone does not close B2: "By default, any existing `pending` job or workflow in the same
concurrency group will be canceled" and "the new queued job or workflow will take its place", so with three quick
pushes the middle one's pending run is replaced and its diff never checked. `queue: max` would keep pending runs, but
"The combination of `queue: max` and `cancel-in-progress: true` is not allowed", and pull requests keep cancelling. The
group therefore carries the commit for a push (`gate-<ref>-<sha>`) and a fixed word for a pull request: each push run
sits alone in its group, never cancelled or replaced; a pull request's runs still cancel each other, which loses
nothing since each diffs against the PR's base. *Derived* from the quoted rules; no CI run of the new workflow fires on
this branch, the first push to `claude/release-*` after the merge is the check.

**What B2 costs in runs.** *Measured* from the repository's run list (`gh api .../workflows/gate.yml/runs?event=push`,
276 finished push runs, 2026-10-14 to 2026-12-22): 94 cancelled (34%; 72 of 192 on `claude/release-*`), median 0.8 min
before the cancel; successes median 16.8 min. *Derived*: those 94 would now run to their end, at most about
94 × 16.8 − 280 ≈ 1300 runner-minutes over the ten weeks, about +40% on the 3030 minutes the push runs used. An upper
bound: the old figures are the whole gate, and a docs-only push now runs the product part alone. Runs on the same branch
now overlap instead of replacing each other.

**m1** README step 5 reads "--parts product skips the lab tools' and the native client's". **m2** README and here: each
extra job pays a runner's setup again (165 s in run 50850980975), so a push that runs all three parts costs about
2 × 165 s more runner time than one job did; not removed (not asked). **m3** named in README: a red lab or native job
stays on its own push, and a later docs-only push can leave a green run at the tip; the branch's last run alone no longer
says the branch is whole.

Gate here (4-core cloud container): `--parts lab,native` green in 276 s, five skips by name
([`gate-lab-native.log`](../GATE-LAB-ASIDE-FIX/gate-lab-native.log)); the product part stops at its prerequisites (no
WASM client, as before, [`gate.log`](../GATE-LAB-ASIDE-FIX/gate.log)); its steps this change touches run by hand:
`gate-parts_test.sh` green, comment budget ok, `check_links.py` the same 3 unresolved as on `3e1ccc0fc`.
