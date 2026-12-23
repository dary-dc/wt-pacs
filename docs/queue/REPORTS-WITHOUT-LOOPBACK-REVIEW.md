state: started
started: 2026-12-23 19:27 UTC
heartbeat: 2026-12-23 19:30 UTC
by: haRjCbQj
outputs: (none yet)

## Plan

Blind (§Reviews; this session wrote none of PR 772). Read PR 772 (`claude/reports-without-loopback`) against its brief.
1. The theory: re-read nginx's docs and `ngx_http_proxy_module.c` / `ngx_http_upstream.c` for the quotes in ADR §4, verbatim.
2. Rerun `lab/visit-report/receiver.sh` on nginx 1.24.0, 1.28.x and mainline built from nginx.org sources: the new form green, the
   body-left-unread mutant red, the old form interleaved; recompute the result's claims from the pushed rows.
3. Look for a simpler form (e.g. `return` after `proxy_pass`-less body read; `client_body_in_single_buffer`), and for what the
   dead-upstream form costs: an error log line per report, `proxy_next_upstream`, 502 counting, keepalive.
4. Nothing outside the brief changed (diff against release-v0); the tests the branch names rerun; gate parts this container can run.
Ends "ready to merge: branch, commit" or fix rows appended with their reviews.

## Resume

2026-12-23 19:30 UTC: reruns done in scratch (all green as claimed; quotes verified); next: repo tests (entrypoint_test, visit_kept_test, compose_test, comment budget), the full diff for scope, the gate --quick, then rows+findings to docs/queue/REPORTS-WITHOUT-LOOPBACK-REVIEW/
2026-12-23 19:28 UTC: read PR 772 at 0017a976d (diff, rows, ADR §4); next: build nginx 1.24.0/1.28.3/1.31.11 from nginx.org in scratchpad/ng, rerun lab/visit-report/receiver.sh new+unread, probe edge cases (no-live-upstreams log, error_page inheritance, h2)
2026-12-23 19:27 UTC: claimed. Next: the brief.

## Result
