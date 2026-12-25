state: started
started: 2026-12-25 20:31 UTC
heartbeat: 2026-12-25 20:34 UTC
by: DoUWVbeD
outputs: (none yet)

## Plan

Blind (§Reviews): this session wrote none of PR 905 (`claude/simplify-build-and-deploy` bbb16a357, 11 commits on `claude/release-v0` 9c7399ff8).
Per commit, against `what-stays-list.md` items 30, 32, 33, 35-39 and the brief: (1) the removal is what the item says and nothing outside it changed;
(2) no user left: `git grep` the merged tree and the app/native line branches for every removed name (build-arm64, -stats, VIEWS, --cert, cert-compression,
lab-classify, CubicClassify, the patch check, the three crates' paths); (3) the simpler form looked for.
Claims rerun: cargo build/test of the product workspace and of `lab/`'s workspace alone; both lock files' drift; the deploy steps the container can run.
Mutants redone: name-main-images (`-stats` back) and web-files (a view file dropped). CI's gate and image runs read by `gh api` at bbb16a357.
Merge onto the release's tip (f238db911) in a scratch tree: conflicts, the line-doc size step. Ends "ready to merge: branch, commit" or fix rows. Not merged.

## Resume

2026-12-25 20:34 UTC: read all 11 commits of PR 905 against items 30,32,33,35-39; CI gate+image green read; mutants name-main-images and web-files redone (fail as claimed). Next: cargo builds (root product crates, lab workspace alone), merge onto release tip f238db911, findings.
2026-12-25 20:31 UTC: claimed. Next: the brief.

## Result
