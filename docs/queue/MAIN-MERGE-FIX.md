state: done
started: 2026-12-16 19:50 UTC
heartbeat: 2026-12-16 19:53 UTC
by: PwCd3Du1
outputs: claude/main-merge-fix 579418012, PR 559

## Resume

2026-12-16 19:52 UTC: 19:52 gate --brief running on cdd69ec26 (log to /tmp/wt-ledger/docs/queue/MAIN-MERGE-FIX/gate.log); CI's gate.yml runs on push only for claude/release-* and main, so this branch's own CI cannot run; the review reads the release push CI after merge. Next: push the log, draft PR into claude/release-v0
2026-12-16 19:51 UTC: 19:51 pushed cdd69ec26 on claude/main-merge-fix (scripts/requirements.txt + gate.yml install line; guard test green on 3.11/3.12/3.13 venvs, two mutants red); next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/MAIN-MERGE-FIX/gate.log, then draft PR into claude/release-v0, read push CI
2026-12-16 19:50 UTC: claimed. Next: the brief.

## Result

Done. `claude/main-merge-fix` `579418012`, draft PR 559 into `claude/release-v0`, not merged. Brief's option (a): `scripts/requirements.txt` pins PyYAML 6.0.3 with its CPython 3.11–3.13 x86-64 wheel hashes from PyPI (the cp311 hash matches `lab/av1/metrics/requirements-vdp.txt`). `gate.yml` installs it next to `lab/av1/requirements.txt` with `--require-hashes` and keys the pip cache on both. `allowed` is unchanged.
Measured here: CI's install line succeeds in a fresh 3.11 venv, and with that venv as `$PYTHON` the gate's `import yaml` test passes, so the gate runs the test. The guard's test passes on 3.11, 3.12 and 3.13. Two mutants of `start-worker.yml` (the ledger branch name, the repository clause) each make it fail; both were reverted. `check_links.py` and `comment_budget.sh` pass.
Not run: `scripts/gate.sh --brief` stops at prerequisites because the container has no `wasm-pack`; no tool was installed (log: `docs/queue/MAIN-MERGE-FIX/gate.log`).
Not read: `gate.yml` runs only on pushes to `main` and `claude/release-*`, so the branch has no CI of its own. MAIN-MERGE-FIX-REVIEW reads the step on the release branch's push CI after the merge.
Fixtures: none; the test reads this tree's `.github/workflows/start-worker.yml`.
`main` has the same skip and the same missing install (`origin/main` `55f23d517`); this row rules out editing `main`.
For the owner, in plain words: the release branch's automatic check failed. A test brought in from `main` needs a small Python library that the check machine did not install, so the test was skipped, and the check does not allow skips. This change installs that library, pinned to exact files, so the test runs. It can only be confirmed on the check machine once the review merges it. `main` has the same gap, and fixing it there is the owner's call.
