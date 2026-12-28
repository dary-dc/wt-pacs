state: started
started: 2026-12-28 01:16 UTC
heartbeat: 2026-12-28 01:52 UTC
by: KNiALRyD
outputs: claude/client-under-its-key cc2adae14a, PR 1075; proof claude/client-under-its-key-by-hand bf72479b04

## Plan

Decided by the brief: the fault is shown before the fix, by the proof's own update and way-back cells (from f893d7743, from 8d8f81d40), the viewer opened after each.
Options, simplest first: (1) the site's keyed alias rewritten by `render` to a host folder `/srv/wt-pacs-kept`, filled at `page` by the image's own `keep-client.sh` (one definition of what is kept) when the page has `client.key`; the way back touches the live build so the next update keeps it. (2) each page folder its own `kept/`: rejected, the way back would lose the build it leaves. (3) a container started for the page: rejected, a second web service on the host.
Proof: a new workflow on `claude/client-under-its-key-by-hand` (this branch plus the workflow, never merged), the two cells only; the web image built from the pushed tree and tagged as NEW, the server image release-v0's at the merge base (the change touches no server code); `docker pull` of those two tags served from the saved images, as the managed cell shadows nginx.
Run 1 at the unfixed page: check and viewer fail after the update. Run 2 at the fix: check fetches a keyed module, viewer passes after update, back and update again; undo leaves the host as found.
Then: deploy/README.md and BY-HAND.md wording, gate, PR 1075 body, line doc.

## Resume

2026-12-28 01:52 UTC: Evidence and docs pushed: claude/client-under-its-key cc2adae14a, PR 1075 body updated; mutant run 52204391318 red (404). Next: read CI gate on cc2adae14a (gh api repos/dary-dc/wt-pacs/commits/cc2adae14a/check-runs), then ledger.py done
2026-12-28 01:50 UTC: Run 1 52201586064: both cells' viewer fail after update and update again, pass after back. Run 2 52201725811 (5cc2d7d979): both green, viewer after each, host as found. Mutant 5e0a487492 (render's keyed sed removed) run 52204391318 in flight; revert bf72479b04 [skip ci]. Next: evidence section in docs/design/deploy-from-zero/server-alone.md, BY-HAND §What the proof ran, line doc, PR 1075 body
2026-12-28 01:44 UTC: Run 1 (52201586064, b0f5b55ed3, unfixed page): from-8d8f81d40 shows the fault: viewer 'no result in 300 s' after update and update again, passes after the way back (unkeyed 8d8f81d40); gate --quick cannot run here (no wasm-pack; not installed by rule). Next: run 1's f893 job and run 2 (head_sha 5cc2d7d979)
2026-12-28 01:22 UTC: Fix pushed: claude/client-under-its-key 9d6c32d8ea; proof branch 5cc2d7d979 (run 2) and b0f5b55ed3 (run 1, fault) running by-hand-keyed. Next: gate on claude/client-under-its-key, read both runs (gh api actions/runs?head_sha=...), evidence in docs/design/deploy-from-zero/server-alone.md
2026-12-28 01:21 UTC: Run 1 (fault, unfixed page) pushed: claude/client-under-its-key-by-hand b0f5b55ed3 runs .github/workflows/by-hand-keyed.yml. Next: the fix on claude/client-under-its-key (render's keyed alias to /srv/wt-pacs-kept, page fills it with keep-client.sh, back touches the live key, check fetches a keyed module), merged into the proof branch for run 2
2026-12-28 01:18 UTC: release-v0 merged into claude/client-under-its-key at ca31055f5b (viewer.js imports relative, design.md both lines). Next: plan pushed; proof branch claude/client-under-its-key-by-hand with by-hand.yml running NEW=this branch's web image built in the job, viewer after update and back
2026-12-28 01:16 UTC: claimed. Next: the brief.

## Result
