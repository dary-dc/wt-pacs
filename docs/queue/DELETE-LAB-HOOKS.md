state: done
started: 2026-12-06 08:21 UTC
heartbeat: 2026-12-06 08:58 UTC
by: a1bWuMfv
outputs: claude/delete-lab-hooks b8e35c57b (from claude/release-2026-12-04 abc59e2c7; docs/client/evidence/lab-hooks.md, docs/lines/client.md); no PR, not merged; DELETE-LAB-HOOKS-REVIEW appended
## Resume

Done 2026-12-06 08:58 UTC. Nothing to resume. Next: DELETE-LAB-HOOKS-REVIEW (a session that wrote none of it).

## Result

Ten deletion probes on `claude/delete-lab-hooks`, one a commit (evidence: `docs/client/evidence/lab-hooks.md`):
* Kept deleted: `startOnNeed`, `recycleAtBytes` (+ consumer `recycledAt`), `readMin` (TS bundle re-pinned), `View.tick`; product -123 +7
  lines, tests/rigs/lab -223 +37. Broke only their own tests (recycle: 2 rig checks per client, restored and seen to fail; readMin's rig
  clause becomes a duplicate of the default reader's). startOnNeed's test rewritten as the pool's asks-first/per-decoder clause, 2 mutants killed.
* Probed and reverted, each with its reason: `survival` overrides (the tests' only way to shorten deadlines: 6 unit checks fail);
  `cfg.transport` (product: the page picks TS/WS/WASM through it; the inventory's "lab switch" reading is wrong); View `lab`/`ledger`/`check`
  and the view worker's half incl. the check import (the viewer check fails: `view.check is not a function`); server `lab_frame_cache.rs`
  (two disk-access arm patches stop applying); server `lab_levers.rs` (the gate's perf counts need `--force-pool-reads`).
* Gate (keep-going copy, full, browser): base abc59e2c7 one environmental failure (Docker Hub, passed on rerun); tip 594831054 nothing
  failing, same 9 skips (ingest build, fetched clips, nginx, Firefox, lavapipe), contract 244/244, viewer check whole, perf counts 9 as baseline.
* Fixtures and limits: one 4-vCPU container, headless Chromium, the gate's synthetic series; stack-to-page check skipped; nothing timed.
* Owner: not a decision. startOnNeed and readMin are your open trades (CPU against a late start / a slow-link re-dial); recycleAtBytes is the
  only iPhone stall workaround. API-V0-OPTIONS reads this; the evidence page's last section explains it in plain words.
