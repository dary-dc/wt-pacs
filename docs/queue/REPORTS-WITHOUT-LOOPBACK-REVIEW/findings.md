# REPORTS-WITHOUT-LOOPBACK-REVIEW: findings on PR 772 (`claude/reports-without-loopback` at `0017a976d`)

Blind: this session wrote none of the work. Read against the brief (`docs/queue-measure-2026-12-22.md` §REPORTS-WITHOUT-LOOPBACK)
and §Reviews, 2026-12-23 19:27-19:45 UTC.

**Verdict: no blocker. Ready to merge: `claude/reports-without-loopback`, `0017a976d`.** It merges onto `claude/release-v0`
`f893d7743` with no conflict (scratch merge `b422b2938`, not pushed), and `docs/lines/release.md` is then 12 288 bytes, at
the gate's limit and not over it.

## What was checked

* **Theory, re-read at source (verbatim).** nginx.org, `ngx_http_core_module`, `$request_body`: "The variable’s value is made
  available in locations processed by the proxy_pass, fastcgi_pass, uwsgi_pass, and scgi_pass directives when the request body
  was read to a memory buffer." `ngx_http_upstream_module`, `down`: "marks the server as permanently unavailable".
  `ngx_http_proxy_module.c`: `rc = ngx_http_read_client_request_body(r, ngx_http_upstream_init);` (1.24.0 line 1023, 1.31.11
  line 970); `ngx_http_upstream.c`: `ngx_log_error(NGX_LOG_ERR, r->connection->log, 0, "no live upstreams");` (1.24.0 line 1549,
  1.31.11 line 1640). The ADR's quotes match these.
* **The claims rerun** (*measured*, `rerun.txt`). Fixture: `lab/visit-report/receiver.sh` from the branch, with nginx 1.24.0,
  1.28.3 (no HTTP/2), 1.29.8 and 1.31.11 built from nginx.org's sources in one Linux cloud container, and curl on
  loopback. Results:
  * The new form passes every check (14 of 14) on all four versions.
  * Today's form (`f893d7743`) also passes them all when its hop's port is free (PORT=8765).
  * With the hop unmade (the script's PORT 18765), today's form answers every POST 502 and keeps nothing, while a GET still
    answers 204. This reproduces the ADR's *measured* failure on all four versions, where the work showed it on 1.31.11 alone.
  * The mutant whose body is never read fails on all four versions.
  * 1.29.8 is the version the web image ships (`deploy/Containerfile`: `nginx:1.29-alpine-slim`). The work did not run it.
* **Probes the work did not make** (*measured*, `probes.txt`, same fixture). Both forms do the same on all four versions:
  * A chunked report is kept.
  * A report sent with `Expect: 100-continue` is kept.
  * A PUT is answered 204 and not kept.
  * Neither "no live upstreams" nor any upstream line reaches nginx's error log.

  A report over HTTP/2 and TLS is kept by the new form on 1.24.0, 1.29.8 and 1.31.11.

  Every probe is red under the unread mutant. The one warning at start is the template's duplicate `js` mime type, and it
  appears in both forms.
* **Repository tests on the branch.** These pass: `deploy/entrypoint_test.sh`, `deploy/visit_kept_test.py`,
  `deploy/compose_test.py` and `scripts/comment_budget.sh`.
* **Not run.** The gate stops at its prerequisites because `client/transport/wasm/pkg/transport_wasm_bg.wasm` is missing.
  The gate's compose and image steps were not run either: there is no Docker daemon, and the procedure forbids starting one.
  Nothing ran on a host or a phone.
* **Scope.** Outside `docs/` and `lab/`, the change touches three files: `deploy/README.md` (one clause),
  `deploy/nginx/visit-report.conf` and `deploy/nginx/wt-pacs.conf.template` (two lines). Nothing outside the brief changed.
  The line doc's trim removes one merged item and rewords one line.
* **A simpler form, looked for.**
  * `client_body_early_read` is shorter, but it needs nginx 1.31.5 or later, and the image ships 1.29.
  * A `proxy_pass` to a nonexistent unix path needs no `upstream` block. But it tries a connect(), and any local user who
    creates that path receives the reports. Ruled out.
  * An `upstream` with no server is refused by nginx (*measured*, 1.29.8 `nginx -t`: "[emerg] no servers are inside
    upstream").
  * The dead upstream is therefore the simplest stock form on 1.24 and later. It also removes the old hop's location and its
    allow/deny rules: 8 lines in and 7 out.
* **The follow-on row.** `deploy/BY-HAND.md` on `claude/host-by-hand` renders the whole template, so it inherits the
  `upstream`. Its name check must add `visit_report_body`, which BY-HAND-NO-INNER's brief already names.

## Minors (for the gathering row; no fix row for them alone, §Rules of this file)

* **m1.** ADR §4's correction names 1.24.0, 1.28.3 and 1.31.11, not the image's 1.29.x. It could add "and 1.29.8, the image's
  (the review's rerun)".
* **m2.** `deploy/nginx/visit-report.conf` reads `proxy_pass http://visit_report_body;`, which looks like a real backend to a
  reader of that file alone. The pointer saying it is never connected to lives only in the template. A pointer at the
  `proxy_pass` line itself would help.
* **m3.** ADR §4 has one line of about 200 characters (the `ngx_http_proxy_handler` sentence). This is wording only.
