state: started
started: 2026-12-11 18:03 UTC
heartbeat: 2026-12-11 18:30 UTC
by: KhU7LcGA
outputs: this file (claimed; nothing read yet)

## Resume

2026-12-11 18:11 UTC: images built and compared (prod server identical, prod web differs only in the nginx template, /lab/ 404 identical; dev web adds 7 lab files); mutants run; M1 found (a prod web set carrying all seven lab modules passes the gate). Merge commit made locally (claude/release-v0 7c5d22c4a + 7742e8f00, tree equal to the branch). Running: scripts/gate.sh whole on the merged tree. Next: push the merge if green, the result here, DONE.log.

2026-12-11 18:04 UTC: diff read (16 files). Running: prod images of claude/release-v0 7c5d22c4a and of the branch 7742e8f00, and the branch dev pair, built locally (dockerd by hand, REGISTRY=mirror.gcr.io/library, BUILD_CA=/root/.ccr/ca-bundle.crt), to compare. Next: compare, mutants, then the merge and the gate on the merged tree.

Claimed. Next: read docs/queue/IMAGES-DEV-PROD-BUILD.md, the corrected proposal (docs/queue/IMAGES-DEV-PROD.md), PR 520's
branch claude/images-dev-prod-build against claude/release-v0; build the default image on both and compare; read the
setting everywhere; mutate; then merge --no-ff into claude/release-v0 with the gate green on the merged tree.
