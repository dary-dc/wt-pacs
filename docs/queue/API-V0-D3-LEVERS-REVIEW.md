state: done
started: 2026-12-09 18:26 UTC
heartbeat: 2026-12-09 18:49 UTC
by: E6GzDnoU
outputs: findings here; API-V0-D3-LEVERS-REVIEW/mutants.txt, gate-8e56854ea.txt, absence.txt; nothing pushed to claude/api-v0-d3 (no blocker)
## Resume
2026-12-09 18:26 UTC: claimed (docs/queue-client-2026-12-09.md; the files before it have no due row: 11-30's left are local or held, 12-05's all have status files, 12-09's HOST-OUTAGE-REVIEW waits on HOST-OUTAGE, blocked). Next: read the merge 25f93a352 against both parents, mutate viewer-names.test.mjs three ways, re-run the gate on 8e56854ea in a worktree.
2026-12-09 18:27 UTC: the merge re-done (584924c02 + 5e818c787): conflicts only in view.js, viewer.js, docs/lines/client.md, and the merge commit differs from the auto-merge only there; each resolution read against both parents (below). viewer-names.test.mjs: tip passes; the row's three mutants and three of this review's each fail (API-V0-D3-LEVERS-REVIEW/mutants.txt). Next: the gate on 8e56854ea in worktree ../d3 (`git worktree add ../d3 8e56854ea; cd ../d3; scripts/gate.sh 2>&1 | tee gate.txt`), then the result.
2026-12-09 18:34 UTC: gate's prerequisites installed in this container (wasm build, decoders' vendors, cargo-audit, dockerd); the full gate running on 8e56854ea in ../d3.
DONE: no blocker. Next: API-V0-GATHER takes claude/api-v0-d3 at 8e56854ea.
## Result

Reviewed `claude/api-v0-d3` at `8e56854ea` by a session that wrote none of it (by: E6GzDnoU; the branch's rows are qSHrvTTV's and earlier).

1. **The merge `25f93a352`** (*read*): re-done here (`584924c02` + `5e818c787`, `git merge --no-ff --no-commit`): it conflicts in exactly
   `client/view/view.js`, `client/viewer/viewer.js`, `docs/lines/client.md`, and the committed merge differs from the automatic merge in those
   three files only. `view.js`: the release's pointer (`docs/client/evidence/frame-store-owner.md §3`) with D3's `configOf` import;
   `refuseUnstartable` is used nowhere in `client/` or `lab/` at the tip. `viewer.js`: the release's data-flow file whole; against the release,
   the merge's only change is D3's `startOf` change re-applied (`const { refuseWebCodecs, ...forDownloader } = options;`, `...forDownloader`
   spread), the same as D3's own diff from the merge base minus `copyBuffer` and `pack`, which the release had removed. So `levers` in `startOf`
   is the page's module-level `levers` (`viewer.js:51`, from `lab/viewer/levers.js`, whose `transport` is set only by `?wt=`), and
   `transportFile` is left out exactly when the lab pinned a pair. `firstWant`, not a product key, is still taken out by `View.dial` before
   `configOf`. `docs/lines/client.md`: the release's text, D3 and this row added; nothing of either side lost.
2. **`viewer-names.test.mjs`** (*measured*, Node 22): passes on the tip; fails on each of the row's three mutants (the shadow back as
   `...levers`; `startOf(..., options)`; `const headTransport` inside `startOf`) and on three of this review's (a `for (const levers of ...)`,
   an arrow `(options) =>`, a bare arrow `options =>`). Rows: `API-V0-D3-LEVERS-REVIEW/mutants.txt`.
3. **Gate** (*measured*, `PYTHON=<venv of ingest/requirements.txt> scripts/gate.sh`, this cloud container, worktree at `8e56854ea`): every
   step green up to the decoders' docker rebuild, which failed on Docker Hub's HTTP 429 pulling the pinned base image, as it did for the
   row; `client/decode` is byte-identical to `claude/release-v0` `5e818c787`. The three absence checks after it, run by hand: OK
   (`absence.txt`). Contract 244/244, the viewer check every frame exact on ts and wasm, refusals 64/64 on three transports. Skipped by name
   as the gate logs: the ingest builds and stacks end to end, cross-codec arm and Firefox, web host check (no nginx), link profile
   namespace test, native painter and window. Playwright here is 1.63.0, not the README's 1.56.1.

**Findings.** No blocker, no minor. *n1*: the test guards the three names by a source scan, not the behaviour; a test that a pinned
`?wt=` pair yields no `transportFile` would catch any other route to the same bug. Not needed for the gather.

For the owner, in plain words: the branch that types the downloader's settings was brought up to date with the release, and in doing so
one function had to be re-edited by hand. I redid that merge myself and compared it line by line with both sides: the release's version of
the page is kept whole, and the only thing added back is the branch's one change, now under a name (`forDownloader`) that no longer hides
the page's own lab settings. The new test that guards against that hiding really does fail when the hiding is put back, in six different
ways I tried. The full check of the project passes except one step that could not download a build image (a rate limit on the image
registry, not the code); the files that step checks are unchanged from the release. Nothing for you to decide: the branch is ready for the
gather.
