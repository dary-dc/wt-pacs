state: done
started: 2026-12-23 19:27 UTC
heartbeat: 2026-12-23 19:33 UTC
by: haRjCbQj
outputs: ready to merge: claude/reports-without-loopback 0017a976d (PR 772); findings, rerun and probe rows in claude/work-ledger:docs/queue/REPORTS-WITHOUT-LOOPBACK-REVIEW/ (9f32953e2)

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

Done, blind review of PR 772 (claude/reports-without-loopback, 0017a976d): no blocker. Ready to merge: claude/reports-without-loopback, 0017a976d. It merges cleanly onto claude/release-v0 f893d7743, and docs/lines/release.md then sits at exactly the 12 288-byte limit.
Theory: re-read verbatim against nginx's docs and the 1.24.0 and 1.31.11 sources. The ADR's quotes match.
Measured with lab/visit-report/receiver.sh on nginx 1.24.0, 1.28.3, 1.29.8 (the image's version, which the work had not run) and 1.31.11, built from source in a Linux container, curl on loopback:
- The new form passes 14 of 14 checks on every version.
- Today's form also passes when its hop's port is free. With the hop unmade, it answers every POST 502 and keeps nothing.
- The unread mutant fails on every version.
Added probes: chunked bodies, Expect: 100-continue, a PUT, HTTP/2 over TLS, and the error log free of upstream lines. Both forms behave the same, and every probe goes red under the mutant.
Simpler forms ruled out: client_body_early_read needs nginx 1.31.5 or later; a dead unix path invites a local listener; an empty upstream is refused (measured).
Not run: the full gate (the WASM build is missing), the compose and image steps (no Docker daemon), a host or a phone.
Minors for the gathering row: m1, the ADR's correction should name 1.29.8; m2, visit-report.conf needs a pointer at its proxy_pass; m3, one long ADR line. Raw results: rerun.txt, probes.txt and findings.md in docs/queue/REPORTS-WITHOUT-LOOPBACK-REVIEW/.
For the owner: the change that stops nginx calling itself to keep a visit report is correct. It keeps reports on every nginx version tried, including the one the image ships, with the same limits as before. It can be merged.
