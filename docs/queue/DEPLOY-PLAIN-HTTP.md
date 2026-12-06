state: done
started: 2026-12-06 02:36 UTC
heartbeat: 2026-12-06 03:00 UTC
by: eWdmcBpW
outputs: claude/deploy-plain-http at 982ee4ebc (from claude/release-2026-12-07 972b5fe3b), draft PR 498 into claude/release-2026-12-07, not merged; PR body DEPLOY-PLAIN-HTTP/pr-body.md; gate log DEPLOY-PLAIN-HTTP/gate-quick.log
## Resume
Done. DEPLOY-PLAIN-HTTP-REVIEW is next (blind), then CERT-RENEWAL from this branch.
## Result
* With a certificate in TLS_DIR, nginx listens on 127.0.0.1:8765 inside web (the healthcheck and the visit report's hop) and 443 sends `Strict-Transport-Security: max-age=31536000` (map on $https, so never over HTTP: RFC 6797 §7.2). Without one, 8765 is the page as before.
* Why not a compose variable or a redirect: compose cannot publish on a condition; a redirect needs TLS_PORT in the container and serves no reader (WebTransport needs a secure page). Removed: the plain-HTTP copy of the page on a TLS host.
* HSTS value: the RFC's §6.2 example (one year, this name only, no includeSubDomains); it binds every port of the name (§8.3) and is ignored for IP-address hosts (§8.1.1). Quoted in deploy/README.md §Why each step; the checks-from-outside table has the header and a "no plain-HTTP copy" row.
* CI deploy job: a new step with a one-day test certificate checks both from the runner. Run here on the compose pair built from this branch (*measured*, one run, smoke series, MEMLOCK/NOFILE lowered for the sandbox): header present, 8765 reset (curl 56). Mutant: web image rebuilt from the parent's deploy/nginx, both checks fail. Also probed with the pinned nginx image alone (fix, no-cert, parent).
* check_equivalence.sh --local: 19 paths equivalent, 27 hidden. gate --quick: GATE OK, 57 steps, skips are the ingest/native ones this container lacks.
* Not run: a real name in a browser that notes the policy; a host firewall. CI does not run on a PR into a release branch (CI-RELEASE-TRIGGER), so the new step first runs on the release's PR into main.
* For the owner, in plain words: the page used to be reachable twice on a public host, encrypted on 443 and in clear on 8765. Now, once a certificate is installed, the clear copy only answers inside its own container, so nobody outside can read or tamper with the page over plain HTTP. And every encrypted answer tells the browser "for the next year, only ever talk to this name over HTTPS", which stops a downgrade on a hostile Wi-Fi. The cost: for a year after a browser sees it, nothing on that name can be served over plain HTTP. On a laptop with no certificate nothing changes.
