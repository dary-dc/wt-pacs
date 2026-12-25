state: done
started: 2026-12-25 17:26 UTC
heartbeat: 2026-12-25 18:06 UTC
by: SoaVodY6
outputs: claude/simplify-build-and-deploy bbb16a357, PR 905

## Plan

Decided (the owner, 12-25): items 30, 32, 33, 35, 36, 37, 38, 39 of `what-stays-list.md`, as recommended there; not 4, 29, 34.
Branch `claude/simplify-build-and-deploy` from `claude/release-v0` 9c7399ff8; one commit per item, smallest first, the workspace split (38) last.
Order: 30 build-arm64.sh; 35 check_equivalence --cert; 32 -stats tag (image.yml, name-main-images.sh); 33 VIEWS;
39 the gate's patch check; 36 cert-compression (removed: no measured gain on a real chain is on record, checked first); 37 lab-classify; 38 lab crates out of the workspace and Containerfile stage.
Each: first `git grep` the whole tree (client/ server/ common/ deploy/ scripts/ .github/ lab/ docs/ README) for a user the list does not name,
and the app lines' branches (`git branch -r | grep app`, grep there) and the by-hand deploy page; a user found stops that item and is reported.
Check: `scripts/gate.sh --brief` after the set (and `cargo build` per commit for 36-38); the lab crates build alone after 38;
draft PR into `claude/release-v0`; CI's gate and the image workflow on the branch read after the push, or said not to have run.

## Resume

2026-12-25 17:48 UTC: 17:52 UTC (earlier Resume times were wrong by about an hour; the heartbeats are the clock's): CI on 1e9c55869: image workflow (dispatch 51823539273) green, both platforms and manifest; gate red on check_links only (paths-inventory D2), fixed at bbb16a357. Next: read CI's gate on PR 905 at that commit, then done.
2026-12-25 17:41 UTC: 19:05: eight items + line doc at 1e9c55869, draft PR 905 into claude/release-v0. Local gate stops at prerequisites (no wasm-pack); its cargo/deploy steps run by hand, green. Next: image workflow dispatch on the branch, read CI's gate and image runs on PR 905.
2026-12-25 17:35 UTC: 18:45: all eight items pushed on claude/simplify-build-and-deploy. Next: scripts/gate.sh --brief, line doc, draft PR, CI's gate and image runs read.
2026-12-25 17:34 UTC: 18:25: items 30, 35, 32, 33, 39, 36, 37 pushed on claude/simplify-build-and-deploy. Next: 38 the workspace split; gate; draft PR.
2026-12-25 17:32 UTC: 18:10: items 30, 35, 32, 33, 39, 36 pushed on claude/simplify-build-and-deploy. Next: 37 lab-classify, 38 the workspace split; gate; draft PR.
2026-12-25 17:30 UTC: 17:55: items 30, 35, 32, 33 pushed on claude/simplify-build-and-deploy. Next: 39, 36, 37, 38; gate; draft PR.
2026-12-25 17:28 UTC: 17:40: item 30 at dd5038ad7 on claude/simplify-build-and-deploy (pushed). Next: 35, 32, 33, 39, 36, 37, 38, one commit each; then gate, draft PR.
2026-12-25 17:26 UTC: claimed. Next: the brief.

## Result

Done 2026-12-25: the owner's eight yeses (items 30, 32, 33, 35-39 of `what-stays-list.md`) on `claude/simplify-build-and-deploy` at `bbb16a357`, draft PR 905 into `claude/release-v0`, one commit each, the workspace split last.
Removed: `deploy/build-arm64.sh`; the `-stats` tag (image.yml and name-main-images.sh); `VIEWS`; `check_equivalence.sh --cert`; the `cert-compression` feature (five crates out of both locks); `lab-classify` and `Congestion::CubicClassify`; the gate's arm-patch check. `lab/cc-classify`, `lab/noise-ingest`, `lab/http3-get` moved from the product's workspace and image stage into `lab/`'s workspace (no lock drift).
Users searched first, the tree and every app/native line branch's changed files and the by-hand deploy pages: none beyond the list's. One merge conflict to expect: `claude/app-trial-paint-under-page` edits the `exclude` line of `lab/Cargo.toml` that this removes.
Lost, as the list said: the lab scripts' compressed-certificate arms and the cubic-classify run now run at `9c7399ff8` only (said in their READMEs and `ARCHITECTURE.md`).
Checks: CI's gate on PR 905 green at `bbb16a357` (run 51824459764); the image workflow, dispatched on the branch (run 51823539273), built both images on amd64 and arm64: green. Mutated tests: name-main-images (`-stats` back: 4 fail), web-files (a view file dropped: fails). The local `scripts/gate.sh` stops at its prerequisites in this container (no wasm-pack); its cargo, deploy and absence steps ran by hand, green (`docs/queue/SIMPLIFY-BUILD-AND-DEPLOY/`). Fixtures: CI's standard runners and one cloud container; nothing timed.
For the owner: the eight things you said yes to are gone from the build and the deploy, and nothing that runs today used them. The product's Rust workspace now holds only product crates, and an image no longer copies lab sources, apart from the one file the dev frame cache compiles in. Two lab studies that needed those switches can still be rerun at the last commit that had them. The work waits for its blind review (SIMPLIFY-BUILD-AND-DEPLOY-REVIEW) before anything is merged.
