state: done
started: 2026-12-11 19:11 UTC
heartbeat: 2026-12-11 19:53 UTC
by: a4Xp9LSD
outputs: claude/release-v0 17fdb8629..28de81a82 (merge --no-ff of claude/images-dev-prod-build-fix f73ddd5bd, no conflict; PR 521 shown merged); this file and docs/queue/IMAGES-DEV-PROD-BUILD-FIX-REVIEW/ (mutant diffs A, B, D and old/new outputs, gate.txt)
## Resume
2026-12-11 19:53 UTC: done. Nothing to resume. (The Resume lines meant for 19:21 to 19:50 were not written: a shell redirect swallowed them; the heartbeats were.) Gate runs 1 to 3 stopped on container setup (the WASM transport build missing; Playwright 1.56.1's browser path; docker.io unreachable), run 4 whole: GATE OK.
2026-12-11 19:11 UTC: claimed. Next: read IMAGES-DEV-PROD-BUILD-REVIEW §Result (M1, m1), the fix's diff (claude/images-dev-prod-build-fix from claude/release-v0), re-run the two mutants, check nothing else changed; then merge --no-ff into claude/release-v0 with the gate green on the merged tree.
## Result

Blind review of `claude/images-dev-prod-build-fix` `f73ddd5bd` (PR 521) against its parent `claude/release-v0` `17fdb8629`. Fixtures: none timed; the web sets built by `deploy/web-files.sh` from the tree; one cloud container. Labels: **measured** (run here), **read**.

1. **Nothing else changed (read).** `git diff 17fdb8629 f73ddd5bd`: four files, +13 -7: `scripts/check_lab_absent.sh` (two roots, `client` to `.`, the exception now `./client/viewer/head.js`), `deploy/web-files_test.sh` (prod no `lab/`, dev exactly seven), `deploy/README.md` §Dev and prod images, `docs/lines/release.md`. `web-files.sh`, the Containerfiles, `image.yml` untouched. The test's seven equal `web-files.sh`'s dev list and both ignore files' `!lab/` JS entries.
2. **M1 closed (measured).** Mutant A (prod copies all seven lab modules): `check_lab_absent.sh` old exit 0, new 1 naming the seven; `web-files_test.sh` old 0, new 1. Own mutant D (prod copies one, `lab/frame-clock/busy.js`, imported by nothing in `client/`): both scripts old 0, new 1. Unmutated: old and new 0.
3. **m1 closed (measured).** Mutant B (dev adds `lab/frame-clock/measure.js`, let into both ignore files): `web-files_test.sh` old 0, new 1 ("dev's lab/ is not head.js's seven"). Without the ignore-file edit both fail on the ignore check, so the mutant needs it, as the fix row's "admitted by both ignore files" says.
4. **Gate (measured)** on the merged tree `28de81a82` (tree equal to `f73ddd5bd`): `PYTHON=.venv/bin/python scripts/gate.sh` **GATE OK in 576 s**, 65 steps, decoders rebuilt to the committed bytes; skipped by name: ingest build steps, lavapipe/Xvfb, fetched stacks, Firefox, root netem, nginx (none reads the two scripts). Container setup only: Playwright 1.56.1's `chromium_headless_shell-1194` path pointed at the container's 1243; dockerd given `mirror.gcr.io` as registry mirror. Earlier runs stopped on that setup, not on the change.
5. **Merged** `--no-ff`, pushed: `claude/release-v0` `17fdb8629..28de81a82`. No blocker, no fix row.
6. **n1 (nit, read).** The seven are listed in `web-files.sh`, both ignore files and now the test's literal; the test is what catches drift between them, so this is by design (the proposal's "exactly item 5's set").

**For the owner, in plain prose.** The fix closes the one weakness the last review found: the local check that keeps lab code out of the shipped page now looks at every file the shipped page carries, not only its `client` folder, and the file-list test now says plainly that the shipped page has no lab folder and the dev page has exactly its seven lab files. I broke each rule on purpose, three ways, and watched the old checks miss it and the new ones catch it. Nothing else in the change touches what ships. The whole gate is green on the merged release branch, and the fix is now in `claude/release-v0`. No decision is asked of you.
