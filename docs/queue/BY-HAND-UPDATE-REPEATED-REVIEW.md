state: started
started: 2026-12-28 02:14 UTC
heartbeat: 2026-12-28 02:27 UTC
by: mmW1nWN6
outputs: (none yet)

## Plan

Decides: whether PR 1087 (`claude/by-hand-update-repeated` `957833509`) is ready to merge into `claude/release-v0`.
1. The failing cell rerun: `download-fails` alone, from PR 1087's tip, with the old block (release-v0's `BY-HAND.md`)
   and the new one, each on a review branch of its own (by-hand.yml's trigger and matrix only changed there).
2. Mutants redone, not the worker's: the `&&` before `docker stop` dropped; `page`'s `rm -rf` dropped (its
   `docker rm -f` kept). Each must turn the cell red.
3. Read the diff: nothing outside the brief changed; the simpler form looked for; the evidence's rows match its table.
Ends "ready to merge: branch, commit" or fix rows. The review branches are never merged.

## Resume

2026-12-28 02:27 UTC: runs read (new green, old and both mutants red); raw rows and findings.md pushed; verdict no blocker. Next: CI gate (product) on 957833509 (run 52207469079), then ledger.py done.
2026-12-28 02:16 UTC: four download-fails runs in flight (new 52208063197, old 52208067720, mutant-chain 52208073543, mutant-page 52208080947); merge onto release-v0 clean, line docs within size, links 3 pre-existing, comment budget ok, local gate stops at the missing WASM build; CI gate (product) on 957833509 running. Next: read the runs, copy raw rows to docs/queue/BY-HAND-UPDATE-REPEATED-REVIEW/, findings, done.
2026-12-28 02:15 UTC: 2026-12-28 02:25 UTC: four review branches pushed from PR 1087's tip 957833509, by-hand.yml limited to the download-fails cell and triggered on them: -review-new b87462e1e, -review-old (release-v0's BY-HAND.md), -review-mutant-chain (the && after mv dropped), -review-mutant-page f1819540f (rm -rf dropped). Next: read their by-hand runs (gh api repos/dary-dc/wt-pacs/actions/runs?branch=...), then the findings and result.
2026-12-28 02:14 UTC: claimed. Next: the brief.

## Result
