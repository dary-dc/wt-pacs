state: done
started: 2026-12-16 14:59 UTC
heartbeat: 2026-12-16 15:12 UTC
by: 9PQuMMMk
outputs: claude/arm-image, 2f6a2d544, PR 555

## Resume

2026-12-16 15:12 UTC: Image run 49826930906 green: both legs, manifest (5 tags, amd64+arm64 each), server-tests-arm64 180/180. 2f6a2d544 adds deploy/README.md §ARM64 shown + release line row. Next: gate --brief, draft PR into claude/release-v0, done.
2026-12-16 15:01 UTC: 6df8db262 on claude/arm-image: image.yml as plan (a), a matrix job per runner (ubuntu-24.04, ubuntu-24.04-arm; GitHub's page: 'Use of the standard GitHub-hosted runners is free and unlimited on public repositories', arm64 4 CPU/16 GB) pushing <sha>[-dev]-<arch>, a manifest job joining <sha>, <sha>-dev, <sha>-stats, and server-tests-arm64 (cargo test -p series-server). Dispatched image on the branch; next: read the run, imagetools inspect, correct deploy/README.md §ARM64, draft PR into claude/release-v0.
2026-12-16 14:59 UTC: claimed. Next: the brief.

## Result

Draft PR 555 (`claude/arm-image` at `2f6a2d544` into `claude/release-v0`): `image.yml` builds natively on `ubuntu-24.04` and `ubuntu-24.04-arm` (plan (a); QEMU not needed), pushes `<commit>[-dev]-<arch>`, and a `manifest` job joins `<commit>`, `<commit>-dev`, `<commit>-stats` for both platforms; a job runs `cargo test -p series-server` on ARM64.
Measured (image run 49826930906, dispatched on the branch at `6df8db262`): all four jobs green; arm64 leg 4 min, amd64 6.5 min, both under the 30 min timeout; lab-module check passed on both; `imagetools inspect` shows linux/amd64 and linux/arm64 under all five tags; 180 of 180 server tests pass on ARM64.
Source quoted: GitHub Docs, GitHub-hosted runners: "Use of the standard GitHub-hosted runners is free and unlimited on public repositories" (arm64 Linux 4 CPU / 16 GB).
Fixtures and limits: the runner only; no image run on another ARM64 host; the container's gate stops at prerequisites (no WASM build; gate.log) so CI's gate on the merge push is the code check; `gate.yml` does not run on PRs into `claude/release-v0`.
`deploy/README.md` §ARM64 corrected in place, *derived* to shown; release line V0 row added.
For the owner, in plain words: the server and web images now exist for ARM64 machines as well as the usual Intel/AMD ones, under the very same names. A machine pulling an image gets the build for its own processor automatically, so the lab host is unaffected and the ARM64 demo host can pull today once the review merges this. The tests passed on a real ARM64 machine at GitHub; nothing has yet run on the demo host itself.
