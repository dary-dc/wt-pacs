state: done
started: 2026-12-28 01:16 UTC
heartbeat: 2026-12-28 02:09 UTC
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

Done. The fault, the fix and a mutant were run on the by-hand proof's update and way-back cells, from 8d8f81d40 and from f893d7743 (x86-64, Ubuntu's nginx 1.24.0). The workflow `by-hand-keyed.yml` on `claude/client-under-its-key-by-hand` is not for merging. NEW's web image was built on the runner, and its server image is 8f4e57e66's.
Before the fix (run 52201586064): the viewer showed nothing within 300 s after the update and after the second update, in both cells. It worked after the way back to the unkeyed commit (*measured*).
Fix (claude/client-under-its-key cc2adae14a, PR 1075 updated): `render` points the keyed alias at /srv/wt-pacs-kept. `page` fills that folder with the image's own keep-client.sh when the page has a client.key. The way back marks the build it returns to as newest. Check fetches viewer.js under the key, and undo removes the folder.
After the fix (run 52201725811): in both cells every check and every viewer passed (3/3 exact after the update, the way back and the second update, over WT and WS), and the host was left as found.
Mutant, with render's alias left as it was (run 52204391318): both cells failed at the update's check, keyed viewer.js 404.
Limits: both old commits have no key, so a keyed-to-keyed update on a by-hand host and the way back's touch were not run. One runner type and one nginx; the images were built rather than pulled.
Gate: this container stops at the prerequisites (no wasm-pack, not installed by rule). CI's gate on PR 1075 at cc2adae14a passed in full.
Evidence: docs/design/deploy-from-zero/server-alone.md §The client under its build key. Raw rows are in docs/queue/CLIENT-UNDER-ITS-KEY-BY-HAND/run-*/.
For the owner: a server set up by hand used to show a blank viewer after updating to the keyed page, because the code it names was never copied where the site looks for it. The update now copies it into one folder on the host, so both the updated page and the way back work. CLIENT-UNDER-ITS-KEY-BY-HAND-REVIEW is next.
