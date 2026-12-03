state: started
started: 2026-12-03 07:06 UTC
heartbeat: 2026-12-03 07:34 UTC
by: ghbSqtte
outputs: PR 479 (claude/several-series-sets ade2f4274 into claude/eval-release, draft, opened by this row); its §Review to come
## Resume
Merged tree local only (ade2f4274 + eval-release dee246400, clean, 09c86f46e). Done: the gate on it, green up to the decoders'
rebuild (no Docker daemon; the branch touches no decoder), the three absence checks by hand OK (gate.log here); the plan's test
mutated by hand, 4 of 4 killed. Running: `scripts/demo-series.sh` on every set (the BUVFM archive's first download was cut at
1.24 GB, resumed with curl -C -, its SHA-256 the pin), then `open-every-id.mjs DIR` from the merged tree's root. Then the PR
(gh api REST) with §Review; merge only if RELEASE-REVIEW has not claimed (Amendment 8).
