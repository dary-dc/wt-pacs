state: started
started: 2026-12-06 03:06 UTC
heartbeat: 2026-12-06 03:13 UTC
by: y5t11zVJ
outputs: findings in this file; nothing merged

## Resume

2026-12-06 03:13 UTC: setup done (nginx 1.24 apt; vendor fetched; wasm32 + wasm-pack; transport WASM built; cargo build --release). check.mjs on the tip
9e3e25166: 48/48. Running in sequence (worktree /home/user/tos): check.mjs with the parent's viewer.js (133924314), mut-page.sh, mut.sh.
Next: the review's probe re-aimed (a kept Send at N=24 and N=400: one line while visible, never two), then scripts/gate.sh --quick,
then the findings here. Found so far, not blocking: docs/defaults.md's `?metrics` row still names the removed address.
