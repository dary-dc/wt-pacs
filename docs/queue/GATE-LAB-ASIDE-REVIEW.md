state: done
started: 2026-12-22 22:44 UTC
heartbeat: 2026-12-22 22:56 UTC
by: mSY2twrf
outputs: findings docs/queue/GATE-LAB-ASIDE-REVIEW/findings.md at 051bac3d4; PR 676 not merged

## Resume

2026-12-22 22:46 UTC: 22:58 UTC: read diff 524e57ed0..3e1ccc0fc (PR 676). Candidate findings: native path set misses client/contract, fixtures, lab/fixtures, lab/scripts (data the native tests read); push-diff + cancel-in-progress lets a lab/native change escape. Next: rerun gate-parts_test + mutants, --parts native/lab, write findings to docs/queue/GATE-LAB-ASIDE-REVIEW/findings.md
2026-12-22 22:44 UTC: claimed. Next: the brief.

## Result

Done, not ready to merge: `claude/gate-lab-aside` 3e1ccc0fc (PR 676) has two blockers; findings `docs/queue/GATE-LAB-ASIDE-REVIEW/findings.md`.
Holds (measured here): every old gate command runs exactly once in the new gate; the absence checks, four deploy tests and host-name guards sit in the product part, which runs every time; gate.sh by hand runs all three parts; gate-parts_test.sh green, 4 new mutants caught; nightly loses its schedule only.
B1: the native part's paths miss the data its tests read (client/contract, fixtures, lab/fixtures/window_grey16, lab/scripts/gen_frame_pnm.py, lab/av1/requirements.txt). Measured: one byte changed in the smoke fixture hangs a native test, and gate-parts.sh does not pick the native part for it.
B2: gate.yml still cancels a running push run when the next push lands, and each push diffs against the one before. A quick docs-only push hides the earlier push's server or lab change from the lab and native jobs. Derived from GitHub's documented rule, not run in CI.
m1 README wording, m2 the setup each extra job repeats isn't in the minutes, m3 a later docs-only push can leave a green tip over a red lab job.
Fixture: 4-core cloud container, no ingest build, no WASM client, no CI run of the new workflow.
Fix row GATE-LAB-ASIDE-FIX and its review appended.
For the owner: the split is sound and no product guard left the every-time gate, but two small holes let a native or lab check miss a change it needs. Both are one-file fixes, now queued.
