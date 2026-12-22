# JUMP-WAIT-REVIEW: what ran by hand at `0e5fd1813`

The container's gate stops at its prerequisites (`gate.log`): no `client/transport/wasm/pkg/` and no `wasm-pack` to build it
(not installed: the worker's procedure step 6). Run by hand instead:
* `bash client/transport/ts/build.sh`: committed `dist/` unchanged.
* `node client/transport/downloader.test.mjs`: ok.
* contract (a scratch copy of `run.mjs` without the WASM check): `transport-ts` 89/89, `transport-ws` 71/71, 6 not applicable.
* `scripts/comment_budget.sh`: ok. `scripts/check_links.py`: 3 unresolved, in files the PR does not touch.
* Nine mutants (findings.md): six killed, three survive (m1, m2).
* `jump_wait_summary.py` on the rows: `summary.md` and `aa/` reproduced.
