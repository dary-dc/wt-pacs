state: done
started: 2026-12-11 18:41 UTC
heartbeat: 2026-12-11 19:10 UTC
by: MK1NHnFH
outputs: claude/images-dev-prod-build-fix 5ce5d55d0 (M1), a373f2b8c (m1), f73ddd5bd (deploy/README.md, docs/lines/release.md), from claude/release-v0 17fdb8629; draft PR 521 into claude/release-v0, not merged; docs/queue/IMAGES-DEV-PROD-BUILD-FIX/ (the mutants' outputs, gate.txt)
## Resume
2026-12-11 19:10 UTC: done. Nothing to resume. Next: IMAGES-DEV-PROD-BUILD-FIX-REVIEW (a session that wrote none of this).
2026-12-11 18:55 UTC: the second run stopped at step 22 (playwright 1.56.1 wants chromium_headless_shell-1194; the container has 1243, linked under 1194 in /opt/pw-browsers); step 22 passes by hand. Gate run 3 started on f73ddd5bd.
2026-12-11 18:49 UTC: prerequisites installed; a gate run broke when this session switched branches under it (not the change); re-run started 18:49 on the branch at f73ddd5bd: `PYTHON=.venv/bin/python scripts/gate.sh`.
2026-12-11 18:44 UTC: docs pushed (f73ddd5bd). The first gate run stopped at its prerequisites (no WASM client build in this container): installing them as README.md §Prerequisites says, then `scripts/gate.sh` whole on the branch. Next: the draft PR into claude/release-v0, the Result, done, DONE.log.
2026-12-11 18:43 UTC: M1 and m1 pushed; both mutants run against the old and new scripts (A: the product set copies the seven lab modules; B: dev adds an eighth lab file, admitted by both ignore files): both pass the old scripts, both fail the new. Running: `scripts/gate.sh` whole on the branch. Next: the draft PR into claude/release-v0, the Result, done, DONE.log.
2026-12-11 18:41 UTC: claimed. Next: a line branch claude/images-dev-prod-build-fix from claude/release-v0; M1 (check_lab_absent.sh searches the whole prod web set), m1 (web-files_test.sh: prod no lab/, dev lab/ exactly the seven); each mutant run; the gate; draft PR into claude/release-v0.
## Result

Fixtures: none timed; the web sets built by `deploy/web-files.sh` from the branch's tree; one cloud container. Labels: **measured** (run here).

1. **M1 closed** (`5ce5d55d0`): `scripts/check_lab_absent.sh` runs its `find` and its lab-name `grep` over the whole prod web set (`.`), not `client/` only; `head.js` stays the one exception (`./client/viewer/head.js`).
2. **m1 closed** (`a373f2b8c`): `deploy/web-files_test.sh` fails if prod has a `lab/`, and if dev's `lab/` is not exactly the seven modules `head.js`'s lab gate imports (a literal sorted list, `LC_ALL=C`).
3. **Mutants (measured)**, each against the old scripts (`17fdb8629`) and the new: A, the product set copies all seven lab modules: old `web-files_test.sh` and old `check_lab_absent.sh` exit 0; new ones exit 1 ("prod carries lab/", and 7 paths named). B, dev adds `lab/frame-clock/measure.js`, admitted by both ignore files: old test exit 0, new exit 1. Outputs in this row's folder.
4. **Gate (measured)**: `PYTHON=.venv/bin/python scripts/gate.sh` whole on `f73ddd5bd`: **GATE OK in 838 s**, 65 steps, the decoders rebuilt to the committed bytes; ten steps skipped by name (ingest build, lavapipe/Xvfb, fetched stacks, Firefox, root netem, nginx), none of which reads the two scripts. Playwright 1.56.1's `chromium_headless_shell-1194` linked to the container's 1243 (container only). Two earlier runs stopped on this session's setup (a branch switch under the run; the browser path), not on the change.
5. `deploy/README.md` §Dev and prod images and `docs/lines/release.md` say what the two checks now cover. Draft PR 521 into `claude/release-v0`, not merged; its review merges it.

**For the owner, in plain prose.** The local check that guards "no lab code in the shipped page" had a blind spot: after the dev and prod images landed, it looked only in the page's `client` folder, so lab files copied beside it would have passed. It now looks at everything the shipped page carries, and the file-list test also says plainly that the shipped page has no lab folder and the dev page has exactly the seven lab files it needs. I broke each rule on purpose and watched the old checks miss it and the new ones catch it; the whole gate passes. Nothing that ships changed. No decision is asked of you.
