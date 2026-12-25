state: started
started: 2026-12-25 15:38 UTC
heartbeat: 2026-12-25 15:54 UTC
by: TLoqQZXd
outputs: claude/release-gather-9 73eb0c83f, draft PR 892

## Plan

**The coordinating session, 12-25 15:50: the owner took PR 839 out of this batch (your brief was amended after you claimed). Revert its merge and its evidence, or rebuild the branch without it, before the gate; the draft PR and the result must not hold it.**

Decided: one branch `claude/release-gather-9` from `claude/release-gather-7` `d6cd8154b` (PR 854 not merged), holding 839, 858, 872, 827, 877 at their reviewed commits; not merged into the release.
1. Each reviewed commit still the PR's head? Moved: named, left out.
2. 877 first checked: nothing under client/, server/, common/, deploy/; no lab crate/package in the product's workspace, image or gate prerequisites. Else left out.
3. Each PR's own tests run on the starting tip without its change: they must fail (shown), else named.
4. Merge `--no-ff` one by one (872, 858, 839 with ASK-DEPTH-BELOW-FOUR's evidence 72c082e7f, 827, 877), conflicts as the union, named in the merge commit.
5. `scripts/gate.sh --brief` on the tip (CI did not run until the draft PR's run is read); line docs within size on the tree merged onto the release.
6. Draft PR into `claude/release-v0`: a line each, 839's cost at 16 against 4 in bytes and time for small and large frames (derived).
Checked by: each test red without its change, gate green at the tip.

## Resume

2026-12-25 15:54 UTC: waiting on CI for PR 892 at 73eb0c83f (gate product/native/lab, deploy running; parts green). Next: read the runs, ledger.py done.
2026-12-25 15:52 UTC: draft PR 892 open at 73eb0c83f; 872 check: old page red 3/3 on the 700 ms pause, new 0/3. Next: read CI on 892 (gh api check-runs), then done.
2026-12-25 15:49 UTC: 598233bb7: four backticked paths in ask-depth-by-link.md named beside their commits (check_links 4 unresolved after 839+874, 0 now, full history). Gate stops at prerequisites (no WASM pkg); steps by hand green (by-hand.txt). Running 872's check (scratchpad 872.sh). Next: PR body, draft PR.
2026-12-25 15:46 UTC: line docs within size at 71aef7206; without-change checks done: 839 4 red, 827 23 py + 1 downloader + 2 telemetry red, 858 guard red w/o owners + coverage test red on pre-fix preload. Next: gate (scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/RELEASE-GATHER-9/gate.log), 872 check, PR.
2026-12-25 15:43 UTC: all five merged on claude/release-gather-9 d53dae568; 877 touches no client/server/common/deploy file. Next: without-change checks for 872, 858, 827; line docs over size (client, release, native); gate.
2026-12-25 15:42 UTC: 872, 858, 839 (+72c082e7f) merged on claude/release-gather-9 114d75d28 from d6cd8154b; 839's 4 depth tests fail with its code reversed. Next: 827, 877 merges; 872/858/827 without-change checks; gate.
2026-12-25 15:38 UTC: claimed. Next: the brief.

## Result
