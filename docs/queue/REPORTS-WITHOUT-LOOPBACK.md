state: done
started: 2026-12-23 19:11 UTC
heartbeat: 2026-12-23 19:23 UTC
by: YVQ76fpK
outputs: claude/reports-without-loopback 0017a976d, draft PR 772 into claude/release-v0

## Resume

2026-12-23 19:21 UTC: f0b11d29b pushed: rows complete (3 versions, mutant, unix hop, no-proxy, early_read, h2); next: ADR §4 correction, merge claude/host-by-hand for BY-HAND.md (INNER gone, §another program), check_equivalence/compose tests, line doc, gate --quick, draft PR
2026-12-23 19:19 UTC: 23beb86df pushed: no-hop form (dead upstream + error_page 502 =204) in visit-report.conf and template, lab/visit-report/receiver.sh green on 1.24.0/1.28.3/1.31.11, unread mutant red, unix hop refuses restart after SIGKILL (rows); next: proxy-less build failure, ADR §4 + README + BY-HAND (merge claude/host-by-hand), check_equivalence/tests, line doc, gate --quick
2026-12-23 19:12 UTC: claimed; branch claude/reports-without-loopback from release-v0 f893d7743, nothing pushed yet; next: build nginx 1.24.0/1.28.x/mainline from nginx.org sources in scratch, test unix-socket and no-hop forms of deploy/nginx/visit-report.conf
2026-12-23 19:11 UTC: claimed. Next: the brief.

## Result

Done: visit reports are now kept with no hop. `proxy_pass` targets an upstream whose only server is marked `down`, so the proxy reads the body and answers 502 without connecting. `error_page 502 =204` then logs the report. Theory: nginx's `$request_body` documentation and `ngx_http_proxy_handler`, quoted in ADR §4.
Option 1, the unix socket, works but was refused. Measured on 1.24.0, 1.28.3 and 1.31.11: the socket is world-writable, and after a SIGKILL the leftover file stops nginx from starting ("still could not bind()").
The mainline `client_body_early_read` also works without a hop, but only from 1.31.5 on; 1.28.3 refuses it.
Measured with `lab/visit-report/receiver.sh` on 1.24.0, 1.28.3 (no HTTP/2) and 1.31.11, interleaved with today's form. Both forms pass every check: a report kept, an automated one not, another site's POST 403, the 16 KiB limit, the rates (6 per address, 31 per host), and reports kept after a reload and after a rotation. The never-read-the-body mutant fails on both forms. One report over HTTP/2 was kept, and a build without the proxy module refuses the configuration.
Fixtures: builds from nginx.org's sources in a Linux container, curl on loopback. No image, compose, Chromium, host or phone was used.
With its hop unreachable, today's form still offers reports and keeps none (502). The new form has no hop to lose.
The full gate was not run: this container lacks the WASM client build and the procedure forbids installing it. The parts run pass: the comment budget, `entrypoint_test`, `visit_kept_test`, `compose_test`, and the line-doc size check on the merged tree.
CI does not run on PRs into `claude/release-v0`. The gate's compose telemetry step therefore first runs at the merge.
Appended BY-HAND-NO-INNER and its review. `deploy/BY-HAND.md` renders the published image's receiver, so it can drop `INNER` only once an image with this change is published.
Outputs: `claude/reports-without-loopback` 3 commits plus the line doc, draft PR 772 into `claude/release-v0`; rows in `lab/visit-report/rows/receiver/`.
For the owner: nginx used to send each report to itself over a local network port just to be able to read it. On some hosts that port may be unreachable, and the page would then offer reports and quietly keep none. Now nginx reads the report and keeps it with no connection at all, on every nginx version tried, with the same limits as before. One port less is used inside the container. The by-hand guide follows once the new image is published.
