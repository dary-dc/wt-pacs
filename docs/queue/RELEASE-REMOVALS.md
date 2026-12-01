state: done
started: 2026-12-01 18:06 UTC
heartbeat: 2026-12-01 18:32 UTC
by: u2gH1Q1G
outputs: claude/eval-release 709c30963 (from 1fdb51eb7; also at claude/release-removals); PR 449 merged; PRs 411, 412, 424 merged by commit (their base is claude/unified, so GitHub keeps them open)
## Resume
Done. Next: RELEASE-FIXES-REVIEW; PRs 453-455 into claude/eval-release now sit on 709c30963 (re-check their merge).
CI on 709c30963: run 46715922734, in progress at the end; it will likely fail only on the "pair's invariants"
skip line that PR 455 removes.
## Result
Four reviewed PRs merged --no-ff into claude/eval-release, in the brief's order: 411 (frame clock's arms, page,
driver; review UNIFIED-REMOVALS-REVIEW, no blocker), 412 (handoff/, same review), 449 (36 lab directories, no
archive tag per Amendment 1; LAB-REMOVAL-REVIEW, no blocker), 424 (five lab crates in lab/Cargo.toml; all five
survive 449; UNIFIED-BUILDS-REVIEW, no blocker). Two docs commits apply the reviews' minors (411 m1/m2: the verdict
driver is f36a747b and the run predates both commits; 449 m1/n1: ten removed paths marked "at e0dd6d4fb").
Removed paths point to e0dd6d4fb: none of the 36 directories changed between it and 1fdb51eb7 (derived, git diff).
424's conflicts: four READMEs of removed dirs stay removed; metadata-store leaves the root, image and ignore file;
noise-ingest (a root member since 413) stays and joins lab/Cargo.toml's exclude, without which cargo would take it
for an orphan of the lab workspace. Both locks resolve --locked; no version added or moved against the base lock.
Measured: lab cargo tests 39 passed in 25 suites; scripts/gate.sh full on 0519a4afd, GATE OK in 723 s, skipped:
pair's invariants, native painter and window, stacks end to end, cross-codec arm and Firefox, nginx. Docs commit
after: check_links 0 unresolved, comment budget ok. Host: one 4-core cloud container, headless Chromium (Playwright
1.56.1's headless shell path symlinked to the preinstalled build). Fixtures: the gate's own only; nothing timed.
Limits: the gate ran once, on the final tree, not after each merge; open, not a blocker: the two locks can drift
(424 review m1); .containerignore lacks noise-ingest's lines that Containerfile.dockerignore has (pre-existing).
For the owner: the release branch lost what nobody runs any more: a frame-clock experiment, an old hand-off note
and 36 lab folders (about 100 000 lines, all still in git history at e0dd6d4fb). The lab's benchmark crates got
their own build file, so the server's image no longer copies them. Every test the container can run still passes.
