state: done
started: 2026-12-06 03:26 UTC
heartbeat: 2026-12-06 03:50 UTC
by: Fd3xhZfn
outputs: findings in this file; nothing merged, nothing pushed to claude/deploy-plain-http (PR 498 stays a draft into claude/release-2026-12-07)
## Resume
Done. No blocker: no fix row appended. M1-M3 are one-line minors for whoever next touches deploy/ (CERT-RENEWAL starts from this branch and may take them). CERT-RENEWAL's need (DEPLOY-PLAIN-HTTP done) was already met.
## Result
* No blocker. With a certificate, 8765 answers only inside web's container and every 443 answer, 404s included, carries `Strict-Transport-Security: max-age=31536000`; without one, nothing changes. Reproduced on the pinned nginx image (*measured*, one run a tree, nginx layer only).
* RFC 6797's five quotes verbatim. The healthcheck and the visit report's hop still reach 8765; no location drops the header.
* Mutants: the parent (both new CI checks fail), 8765 on loopback with no certificate (killed by the deploy job's page checks); HSTS sent over plain HTTP survives every check (M1).
* gate --quick on 982ee4ebc: GATE OK, 57 steps, 574 s; skips: the ingest/native/stacks/Firefox ones this container lacks and the equivalence check (no nginx), run by hand: equivalent on 19 paths, 27 hidden.
* Minors: M1 assert no HSTS on plain HTTP in check_equivalence.sh; M2 deploy/README.md's first "Why" bullet and §The shape still say 8765 is the page; M3 the header row's "if not" names the wrong cause.
* For the owner, in plain words: the change does what it says. On a host with a certificate the page can no longer be fetched unencrypted from outside, and browsers are told to use only HTTPS for that name for a year. I rebuilt the web server's configuration from the branch and from its parent and watched both differences appear and disappear; I also broke it on purpose two ways and saw one caught by the existing checks. The one break nobody catches (sending the HTTPS-only notice over plain HTTP) is harmless in practice because browsers ignore it there, so it is a small missing test, not a bug. Two sentences in the deploy guide still describe the old behaviour.
## Findings

Read blind: `claude/deploy-plain-http` `982ee4ebc` against its parent `claude/release-2026-12-07` `972b5fe3b` (two commits, six
files), the code first, the author's PR body after. **No blocker.**

**Checked, holds.**

* The listener follows the same test that turns 443 on (`entrypoint.sh`: both files in `/tls`), so the two cannot disagree.
  Everything that reaches 8765 from inside still does: the healthcheck is `wget http://127.0.0.1:8765/` (`compose.yml` web) and
  the visit report's hop is `proxy_pass http://127.0.0.1:8765/visit-report-kept` (`visit-report.conf`); no other container or
  script dials `web:8765` (`grep` over the repository: only the laptop path and `scripts/demo-pair*`, which run
  `server/dev-server.py`, not nginx).
* `add_header` is set at the server level only; no `location` has its own, so nginx's inheritance rule (a `location` with one
  `add_header` drops the server's) cannot strip HSTS from any path. Seen on a 404 as on a 200 (below).
* RFC 6797's five quotes in `deploy/README.md` are verbatim (§6.2 at its line 882, the "…" eliding "(there are approximately
  31536000 seconds in a year)"; §7.2 line 984; §8.1.1 lines 1073-1076; §8.3 line 1206), read from rfc-editor.org's text today.
* `check_equivalence.sh --local`'s sed now substitutes `${HTTP_LISTEN}` where it rewrote `listen 8765;`; the gate's run of it
  had no nginx here and skipped it; run by hand with Ubuntu's nginx: "equivalent on 19 paths, 27 hidden" (as the author's).

**Probe** (*measured*, this container, Docker 29.9.3, x86-64; one run per tree; the pinned `nginx:1.29-alpine@sha256:56168782…`
with each tree's `deploy/nginx/` and the smoke series, a placeholder page, `VISIT_REPORTS=1`, a one-day P-256 certificate for
127.0.0.1, ports 18765 and 18443 on loopback; not the full web image, not the server, no real name, no browser, no host
firewall):

| tree | cert | 8765 from outside | 443 `/` | 443 404 | HSTS on 8765 inside | healthcheck | visit report on 443 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| fix `982ee4ebc` | yes | no answer (curl 000) | 200, `max-age=31536000` | 404, `max-age=31536000` | none | ok | 204, one line kept |
| fix | no | 200 | no TLS | no TLS | none | ok | — |
| parent `972b5fe3b` | yes | **200** | 200, **no header** | 404, **no header** | none | ok | 204, one line kept |
| mutant a: `map` default `max-age=31536000` | no | 200, **with the header** | — | — | — | ok | — |
| mutant b: `HTTP_LISTEN=127.0.0.1:8765` always | no | **no answer** | — | — | — | — | — |

The parent row is the author's mutant, reproduced: both of the new CI step's checks fail on it. Mutant b (the certificate-free
path broken) is killed by the deploy job's two `check.mjs` runs on `http://127.0.0.1:8765/`, which come before the new step.
Mutant a survives everything (M1).

**Minors** (none blocks; each a line):

* **M1, nothing asserts HSTS's absence over plain HTTP.** Mutant a (the header on every HTTP answer, against §7.2's "MUST NOT")
  passes the new CI step, `check_equivalence.sh --local` (run: "equivalent on 19 paths", it compares the three isolation headers
  only) and the gate. The effect is
  nil in a browser ("If an HTTP response is received over insecure transport, the UA MUST ignore any present STS header
  field(s)", §8.1), so it is a missing guard, not a fault. One line in `check_equivalence.sh`, which serves without TLS: no
  `strict-transport-security` on the page's answer.
* **M2, `deploy/README.md` §Why each step's first bullet is now half true**: "`web` is published either way: 443 for the page,
  and 8765, plain HTTP, … which, published like 443, the firewall does not close". With a certificate 8765 is published and
  reaches nothing; the next bullet says so, but the two read as a contradiction. A clause: "8765, plain HTTP, the page only when
  no certificate is installed". §The shape's diagram, `HTTPS 443 / HTTP 8765`, reads the same way.
* **M3, the table's "if not" for the header**: "no `strict-transport-security`: no certificate reached web". Without a
  certificate 443 does not answer at all, so the first row's "no answer" already covers it; a page on 443 without the header
  means a web image older than this change. Say that.

**Not checked here.** The full compose pair (both images built) with the certificate: the author ran it once; I ran the nginx
layer alone, which is all the change touches, and the server's `/supplied` path is unchanged. The new CI step itself on a
runner: CI does not run on a PR into a release branch, so it first runs on the release's PR into `main`.
