state: started
started: 2026-12-11 18:41 UTC
heartbeat: 2026-12-11 18:49 UTC
by: MK1NHnFH
outputs: claude/images-dev-prod-build-fix 5ce5d55d0 (M1), a373f2b8c (m1), f73ddd5bd (deploy/README.md, docs/lines/release.md), from claude/release-v0 17fdb8629; docs/queue/IMAGES-DEV-PROD-BUILD-FIX/ (the mutants' outputs)
## Resume
2026-12-11 18:49 UTC: prerequisites installed; a gate run broke when this session switched branches under it (not the change); re-run started 18:49 on the branch at f73ddd5bd: `PYTHON=.venv/bin/python scripts/gate.sh`.
2026-12-11 18:44 UTC: docs pushed (f73ddd5bd). The first gate run stopped at its prerequisites (no WASM client build in this container): installing them as README.md §Prerequisites says, then `scripts/gate.sh` whole on the branch. Next: the draft PR into claude/release-v0, the Result, done, DONE.log.
2026-12-11 18:43 UTC: M1 and m1 pushed; both mutants run against the old and new scripts (A: the product set copies the seven lab modules; B: dev adds an eighth lab file, admitted by both ignore files): both pass the old scripts, both fail the new. Running: `scripts/gate.sh` whole on the branch. Next: the draft PR into claude/release-v0, the Result, done, DONE.log.
2026-12-11 18:41 UTC: claimed. Next: a line branch claude/images-dev-prod-build-fix from claude/release-v0; M1 (check_lab_absent.sh searches the whole prod web set), m1 (web-files_test.sh: prod no lab/, dev lab/ exactly the seven); each mutant run; the gate; draft PR into claude/release-v0.
## Result
