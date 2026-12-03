state: started
started: 2026-12-03 15:06 UTC
heartbeat: 2026-12-03 15:06 UTC
by: ccdmnJLQ
outputs: findings in this file (blind review of claude/memory-churn 0299a59c7 against claude/eval-release c5b811b9b)
## Resume
Claimed. Next: read the diff (client/decode/frame-buffer.js, decoder.js, decoder.test.mjs, client/README.md), trace every
use of a frame's buffer after transfer, mutate the tests, check §7's claims against lab/viewer/rows/memory-churn*.jsonl,
run the wasm client's viewer check. Worktree: git worktree add <dir> origin/claude/memory-churn.
