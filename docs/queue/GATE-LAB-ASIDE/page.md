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
