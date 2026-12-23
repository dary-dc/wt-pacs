state: done
started: 2026-12-23 17:58 UTC
heartbeat: 2026-12-23 18:11 UTC
by: xfcihDdG
outputs: claude/host-by-hand c1999ac38 (PR 758); mutants claude/host-by-hand-fix-mutant-{studies,folder,inner} caaa2e5a4, dc5d5afaf, 5d20d1976

## Resume

2026-12-23 18:07 UTC: c1999ac38 pushed: results in server-alone.md, line doc; run 51401377975 green at f1f2f3084 (4 runners), 3 mutants red. Next: by-hand run at c1999ac38 green, PR 758 body, ledger done
2026-12-23 18:01 UTC: f1f2f3084 pushed on claude/host-by-hand (B1-B3, m1, reopen step, INNER=8766 runner); mutants caaa2e5a4 (studies), dc5d5afaf (folder), 5d20d1976 (inner) on claude/host-by-hand-fix-mutant-*. Next: read by-hand runs (gh api repos/dary-dc/wt-pacs/actions/runs?branch=...), then server-alone.md results, line doc, done
2026-12-23 17:58 UTC: claimed; brief and findings read; on claude/host-by-hand 07d98c371. Next: B1-B3, m1 in deploy/BY-HAND.md and by-hand.yml, then mutants
2026-12-23 17:58 UTC: claimed. Next: the brief.

## Result

Done on `claude/host-by-hand` (`f1f2f3084` page and proof, `c1999ac38` results and line doc; PR 758 updated, not merged); BY-HAND-REPORTS-FIX-REVIEW next.
B1: `page()` rewrites the site's `alias /studies/` to `/srv/wt-pacs-studies/`; `check()` compares `/series/metadata` with the series' file.
B2: the reports' folder is nginx's worker user's, `0700` (`user` from `nginx -T`, else `nginx -V`'s `--user=`, else `nobody`); step 2's reason quotes nginx.org; the page says it rotates nothing and that one rotation is `mv` then `nginx -s reopen`. *What lands* corrected; `server-alone.md`'s "root, 0700" corrected in place.
B3: setting `INNER=8765` written into the site's plain listen and the report's `proxy_pass`, checked free at step 1. m1: `VISIT_REPORTS`, refused unless 0 or 1. m2 closed by B1's check.
Proof (*measured*, GitHub runners): `by-hand.yml` runs 51401377975 (`f1f2f3084`) and 51402566338 (`c1999ac38`) green on all four: x86-64 nginx 1.24.0 + Chromium, ARM64 nginx.org with `INNER=8766` and the host's nginx on 127.0.0.1:8765, x86-64 1.28.0 without HTTP/2 or a `user` line + Chromium (worker user found as `www-data` from `nginx -V`), x86-64 1.24.0 with `VISIT_REPORTS=0`. After a rename and `nginx -s reopen`: new log 1 line, renamed 2, no `[emerg]`. Series 3/3 exact over WT and WS; host as found; 4.1–4.3 s without the transport per update.
Mutants, one runner each: `/studies/` rewrite removed, red at the first `check` (run 51401421576); folder root's, red at the reopen with four workers' `[emerg] open() … (13: Permission denied)` (run 51401431649 attempt 2: B2's theory now measured; attempt 1 failed in the workflow's setup, 443 in use, as once before); `INNER` left out of `proxy_pass`, red at the first report (run 51401434054). Branches `claude/host-by-hand-fix-mutant-{studies,folder,inner}`.
Limits: runners' loopback, a test CA, the gate's 3-frame grey series, SwiftShader, Chromium only, one rotation by hand (not logrotate). Local gate not run (no WASM build here, log in the row's folder); comment budget ok; line doc 12 288 bytes, also on the merge onto `claude/deploy-from-zero`.
Raw rows: `docs/queue/BY-HAND-REPORTS-FIX/run-51401377975/`.
For the owner: the by-hand guide now serves the series list a viewer opened without a series asks for, keeps your users' reports when the host's nightly log rotation runs (before, they would have gone to the old file), and works on a host where port 8765 is already taken (set INNER). Robots followed it on four machines and each fix was shown necessary by breaking it on purpose.
