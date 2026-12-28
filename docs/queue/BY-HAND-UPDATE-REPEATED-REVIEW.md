state: done
started: 2026-12-28 02:14 UTC
heartbeat: 2026-12-28 02:38 UTC
by: mmW1nWN6
outputs: review of PR 1087 (957833509): ready to merge; findings docs/queue/BY-HAND-UPDATE-REPEATED-REVIEW/findings.md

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

**Done: no blocker. Ready to merge: `claude/by-hand-update-repeated`, `957833509` (PR 1087, into `claude/release-v0`).** Findings and raw rows: `docs/queue/BY-HAND-UPDATE-REPEATED-REVIEW/`.
1. *Measured*, the failing cell `download-fails` rerun alone from `957833509`: new block green (run 52208063197: stopped at curl's `(22)`, server, link and profile untouched, typed again passed, 4.2 s `docker stop` to `healthy`, the other site 736 of 736 probes 200); old block red with all three findings (run 52208067720).
2. Two mutants of this review's own, both red: the `&&` after the profile's `mv` dropped (run 52208073543); `page`'s `rm -rf` dropped (run 52208080947).
3. Read: nothing outside the brief changed; no simpler form found. Merged onto `claude/release-v0` in a scratch tree: no conflict, line docs within size, links (3 pre-existing), comment budget ok. Local `scripts/gate.sh` stops at the missing WASM build. CI on `957833509`: gate (product), gate (lab), parts, deploy all green.
4. Minors, no fix row: m1 (*read*) `page` for the commit already linked removes the live page's folder until it is refilled, off the page's paths; m2 (*theory*) the `.next` file guards a cut mid-body, which the stand-in does not run; the limits could say so.
Limits: GitHub runners, loopback, one run per arm; the 503 is the proof's shell-function stand-in for curl. The review branches `claude/by-hand-update-repeated-review-{new,old,mutant-chain,mutant-page}` are scratch, not to be merged. The release line doc's "its review owed" sits on PR 1087's branch and was left alone (not this row's branch).
For the owner: the fix for typing the update again after a failed download works. With the new instructions, a failed download leaves the running server as it was, and typing the same lines again finishes the update. With the old ones, the same failure stopped the server. Two deliberately broken copies were both caught. Nothing blocks merging it.
