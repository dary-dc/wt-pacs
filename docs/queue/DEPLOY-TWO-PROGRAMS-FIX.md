state: done
started: 2026-12-23 14:13 UTC
heartbeat: 2026-12-23 14:15 UTC
by: rLpLcxcf
outputs: claude/deploy-from-zero aac8a5790, PR 740 updated

## Resume

2026-12-23 14:14 UTC: B1, M1, m1-m6 pushed at 2af7e9014 on claude/deploy-from-zero; next: render check (no docker daemon here), scratch merge onto claude/release-v0, line doc size and links, line doc entry, done
2026-12-23 14:13 UTC: claimed. Next: the brief.

## Result

Done on `claude/deploy-from-zero` at `aac8a5790` (PR 740, draft), documents only, from DEPLOY-TWO-PROGRAMS-REVIEW's findings.
* B1: `server-alone.md` step 8 now sets `server_name <name>;` with one `sed` after the render, quotes nginx.org's "How nginx processes a request" verbatim, and says `<name>` must not already be one of the host's own `server_name`s.
* M1: step 8 says `http2 on;` needs nginx 1.25.1 or later ("This directive appeared in version 1.25.1.", `ngx_http_v2_module`) and gives `listen 443 ssl http2;` for older (the parameter dates from 1.9.5, `ngx_http_core_module`). Both quotes were checked against nginx.org on 12-23.
* m1, m2 (§6 of `deploy-from-zero.md`): where `.env` and certbot's hook live, `deploy.sh`'s clone steps rewritten, and H6 by compare API drops `claude/release-v0`. m3: series in `/srv/wt-pacs-studies`, outside the page's root; going back empties `/srv/wt-pacs` first. m4: labelled *theory*, quoting std's page. m5: `/studies/<id>.metadata.json` and a writable `/reports` named. m6: the `map`, `log_format` and `limit_req_zone` names may clash, and `nginx -t` reports a clash.
* Checked (fixture: this cloud container, no Docker daemon and no nginx): the template was rendered with the seven variables, and the `sed` matched and gave `server_name n.example;`. `nginx -t` in the pinned web image was **not run**, because no daemon is available here.
* Scratch merge onto `claude/release-v0`: no conflict. Every line doc is under 12 288 bytes (`release.md` is 12 165). `check_links.py` shows the same 3 unresolved links as before the merge, all in files this PR does not touch.
For the owner: the steps for running the server's image beside your own nginx now tell your nginx which site name to answer for. They also give the setup line for an older nginx. Its review is next.
