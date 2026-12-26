state: started
started: 2026-12-26 20:03 UTC
heartbeat: 2026-12-26 20:48 UTC
by: rSYE4g9T
outputs: claude/deploy-by-hand-proof e341c5da2, PR 1028 (draft)

## Plan

Decides whether `deploy/BY-HAND.md` holds for the candidate on hosts unlike the lab's.
1. Commit check: `1a5f52324` (claude/release-next) holds `f85ee6319` and `50aacdd88` (done, read from git).
2. `claude/deploy-by-hand-proof` from `claude/release-next`; `by-hand.yml` fires on a push to it; NEW `1a5f52324`, OLD `8d8f81d40`.
3. Cells: the four present; OLD `f893d7743` (nginx received reports); distro nginx 1.24 with `LISTEN="443 http2"`; one cell with `--congestion bbr`
   through a new setting; ARM64 nginx 1.28.2 without the HTTP/2 module; one pinned core half filled by a load beside two cores
   (frames exact, first picture and fill, starvation); an nginx another program manages (site rendered on another machine and handed over,
   no file under its folder edited, no signal); the log driver and its growth (*derived*).
4. Step 1 made one read-only block that prints every fact, proved to change nothing by a snapshot before and after.
5. Read artifacts; raw rows to `docs/queue/DEPLOY-BY-HAND-PROOF/`; correct the page where wrong or silent; draft PR into claude/release-next.
If the push of the workflow file is refused: blocked, refusal quoted.

## Resume

2026-12-26 20:48 UTC: 21:20 draft PR 1028 open. Run 52005898222 on 1cf0c6cdc: 8/10, two stopped on /tmp's own mtime moving (runner noise); folders listed without time, rerun on e341c5da2. Next: read it, then ledger done.
2026-12-26 20:43 UTC: 21:10 run 52004986547 all 10 cells green; raw rows + result.md pushed to ledger. Next: draft PR claude/deploy-by-hand-proof into claude/release-next; read run 52005898222 (1cf0c6cdc); ledger done.
2026-12-26 20:37 UTC: 21:00 run 52004355361: 8 of 10 cells green end to end (managed and f893 stopped on runner-agent noise in step 1's snapshot, fixed in 6bce333ef). Next: read run 52004986547, commit raw rows, write the page's last lines (LISTEN http2, log driver, proof text), draft PR.
2026-12-26 20:29 UTC: 20:45 run 52003703478: all 7 OLD-page cells pass update and keep; the way back's check report was kept by 8d8f81d40's nginx (its regex wants a comma): body fixed in 54487fd39. Next: read run 52004355361.
2026-12-26 20:23 UTC: 20:35 run 52003036705 measured: after an update from 8d8f81d40/f893d7743 the server answers 204 and keeps no report (folder uid 33 0700); the way back's check fails on an empty reports_url. Page fixed in 99a909add (earlier block, check fallback); rerun. Next: read it; append a fix row for the server's silent 204.
2026-12-26 20:18 UTC: 20:25 run 52002415287: every cell stopped on proof noise (step 1 snapshot saw sort's temp files, chattr on links, 443 busy on two runners, raw 503); fixed in 4f3e0f233, rerun. Next: read that run.
2026-12-26 20:13 UTC: 20:40 pushed claude/deploy-by-hand-proof e3c5b6d89 (page + by-hand.yml, 10 cells). Next: read the by-hand run on it (gh api runs?branch=claude/deploy-by-hand-proof), fix page, rerun.
2026-12-26 20:06 UTC: 20:07 commit check passed; reading old pages (58a49f944 installs 8d8f81d40, 6cd68d1ae installs f893d7743; both nginx-receiver era). Next: page + by-hand.yml on claude/deploy-by-hand-proof, push, read run.
2026-12-26 20:03 UTC: claimed. Next: the brief.

## Result
