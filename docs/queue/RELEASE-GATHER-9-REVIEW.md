state: done
started: 2026-12-25 16:15 UTC
heartbeat: 2026-12-25 16:18 UTC
by: U3ECyrVx
outputs: no branch; B1 on claude/release-gather-9 73eb0c83f (PR 892); RELEASE-GATHER-9-FIX and its review appended (work-ledger 3ad005ae8)

## Resume

2026-12-25 16:15 UTC: 16:20 claimed; found B1: PR 839 (eb40e2afb) and 72c082e7f (114d75d28) are in claude/release-gather-9 73eb0c83f against the 15:45 amendment. Next: read the other four merges, rerun one red-without-change, read CI, then append the fix row.
2026-12-25 16:15 UTC: claimed. Next: the brief.

## Result

Not ready to merge: one blocker. Reviewed `claude/release-gather-9` at `73eb0c83f` (draft PR 892 into `claude/release-v0`).
B1: PR 839 (merge `eb40e2afb`) and its evidence `72c082e7f` (merge `114d75d28`) are in the tree, against the owner's 15:45 change. The row's own Plan note asked for their revert; its result and PR body still list 839.
Fix row RELEASE-GATHER-9-FIX and its review appended. They revert `598233bb7`, `114d75d28` and `eb40e2afb`; a scratch revert conflicted only in `docs/lines/client.md`.
Everything else holds (*measured*, this container). The start on `claude/release-gather-7` `d6cd8154b` is right: #854 is still open. Every PR's head is still its reviewed commit, and each merge's second parent is that commit.
Remerge diffs: each conflict was resolved as the union of both sides. The downloader's telemetry line keeps `owed`, `askDepth`, `mediaReads` and `boot`. `macos_build.py` keeps the tip's swaps. The rest are line-doc trims.
827 rerun: its downloader test fails without its change ("telemetry counts the frames asked whose bytes have not come") and passes at the tip. The telemetry tests fail 2 without it.
CI on `73eb0c83f`: product, native, lab, deploy and parts all passed. That run holds 839, so it must be read again after the fix.
For the owner: the batch is fine apart from one thing. PR 839, which you took out, is still merged in it. The fix undoes that merge and its evidence page. Then this batch is checked again.
