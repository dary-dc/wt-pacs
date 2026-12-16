state: done
started: 2026-12-16 15:13 UTC
heartbeat: 2026-12-16 15:35 UTC
by: DFo4eQpz
outputs: claude/release-v0, 62e214fdc (merge of PR 555)

## Plan

Decided: a blind merging review of PR 555 (`claude/arm-image`, 2 commits) into `claude/release-v0`, out of the table's order.
1. Read the diff against the ARM-IMAGE brief: tags unchanged by name, image content unchanged, amd64 still served to the lab host.
2. Read image run 49826930906 myself: four jobs, the lab-module check on both legs, the manifest's platforms, the arm64 test count.
3. With no blocker: merge `--no-ff` at the release tip, gate on the merged tree (a step the container cannot run is named), push.
4. Done once the push's `image` run is green and `imagetools inspect` (the manifest job's log) shows both platforms under the merge commit's tags; CI's gate read too; red is a blocker for the fix loop.

## Resume

2026-12-16 15:20 UTC: Image run 49829967990 at 62e214fdc green, manifest shows amd64+arm64 under all five tags, 180-test arm64 job green. Gate runs at 62e214fdc cancelled by later pushes (PR 546 merge); next: read gate run 49830541448 at e96de243f (contains the merge), then ledger.py done.
2026-12-16 15:14 UTC: Diff and image run 49826930906 read: no blocker (minor m1: the manifest job does not need server-tests-arm64). Merged --no-ff into claude/release-v0 at 62e214fdc and pushed; container gate stops at prerequisites (no WASM build, gate.log). Next: read the push's gate and image runs (gh api repos/dary-dc/wt-pacs/actions/runs?head_sha=62e214fdc2a4406a791876d2ee78d4af86857bea), manifest job log for both platforms, then ledger.py done.
2026-12-16 15:13 UTC: claimed. Next: the brief.

## Result

Done, no blocker: PR 555 (`claude/arm-image`, 2 commits) merged `--no-ff` into `claude/release-v0` at `62e214fdc`.
Read: `image.yml` builds per runner (`ubuntu-24.04`, `ubuntu-24.04-arm`), pushes `<commit>[-dev]-<arch>`, a `manifest` job joins `<commit>`, `<commit>-dev`, `<commit>-stats`; image content unchanged; `lab/host/deploy.sh` pulls the same names, an amd64 host gets amd64.
Measured, branch (run 49826930906, read here): four jobs green; lab-module check ran on both legs; 167+7+1+5 = 180 server tests on aarch64.
Measured, merge push (image run 49829967990 at `62e214fdc`): green; the manifest job's `imagetools inspect` shows linux/amd64 and linux/arm64 under all five tags.
Gate: the runs at `62e214fdc` were cancelled by the next push (PR 546's merge); gate run 49830541448 at `e96de243f`, which contains this merge, green (gate, deploy). The container's own gate stops at prerequisites (no WASM build): `docs/queue/ARM-IMAGE-REVIEW/gate.log`.
m1 (minor): `manifest` does not need `server-tests-arm64`, so a red ARM64 test still publishes the joined tags (the run shows red).
m2 (nit): `image.yml`'s header comment is three lines.
Fixtures and limits: GitHub's hosted runners only; nothing run on the demo host or another ARM64 machine.
For the owner, in plain words: the ARM64 images are now built on every push to the release branch, under the same names as before, and each name serves the right build for the machine pulling it. The merge's own image run showed both builds under every name. The demo host can pull the current release tip today; it has not yet been tried on that host itself.
