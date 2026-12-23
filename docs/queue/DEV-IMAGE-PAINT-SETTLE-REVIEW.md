state: started
started: 2026-12-23 15:18 UTC
heartbeat: 2026-12-23 15:20 UTC
by: u6wWzC3x
outputs: (none yet)

## Plan

Decided: whether PR 748 (`claude/dev-image-paint-settle` at `d819326fa`) makes the development web image build, and nothing else.
1. Read the diff (3 files) against its parent `987a442d2`; look for anything outside the brief and a simpler form.
2. Build what CI builds: `docker compose -f deploy/compose.yml build` with image.yml's development variables. The container has the
   Docker CLI but no daemon (no `/var/run/docker.sock`), and the procedure forbids starting one: so replay each stage's `COPY`s
   into a scratch context filtered by each ignore file, run `web-files.sh` there with the development set, parent and fix.
3. Rerun `deploy/web-files_test.sh` at parent and fix; mutate its two new checks (drop the Containerfile COPY; drop one ignore line
   from one file only) and see each fail, then restore.
4. Read CI's runs on the branch, if any. Gate (`--quick`, no daemon) on the merged tree in scratch.
Ends "ready to merge: branch, commit" or appends the fix row and its review.

## Resume

2026-12-23 15:20 UTC: 15:45 UTC: test fails at each reverted fix and on 3 mutants; one mutant survives (COPY moved to the workspace stage: test passes, build fails) = minor m1. Gate --quick running in /tmp/fix (merged tree = branch; release tip still 987a442d2), log docs/queue/DEV-IMAGE-PAINT-SETTLE-REVIEW/gate.log. Next: write findings.md, done.
2026-12-23 15:19 UTC: 15:35 UTC: replay done (no Docker daemon): parent fails as CI did (cp: cannot stat lab/paint-settle/fence.js) under both ignore files, fix passes; podman's ignore empties lab/http3-get at parent, not fix. Next: web-files_test.sh at parent/fix and the two mutants; then gate --quick on the merged tree.
2026-12-23 15:18 UTC: claimed. Next: the brief.

## Result
