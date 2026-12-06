## What

With a certificate in `TLS_DIR`, the web service no longer serves the page over plain HTTP outside its container, and every
answer on 443 carries HSTS.

* `deploy/nginx/entrypoint.sh`: `HTTP_LISTEN` is `8765` with no certificate, `127.0.0.1:8765` with one. Inside the container
  the healthcheck (`wget http://127.0.0.1:8765/`) and the visit report's hop (`proxy_pass http://127.0.0.1:8765/...`) still
  reach it; the published 8765 reaches nothing (curl: `(56) Connection reset by peer`).
* `deploy/nginx/wt-pacs.conf.template`: `map $https $hsts` and `add_header Strict-Transport-Security $hsts always`, so the
  header goes on 443 alone (RFC 6797 §7.2: "An HSTS Host MUST NOT include the STS header field in HTTP responses conveyed over
  non-secure transport."). Value `max-age=31536000`, the RFC's §6.2 example, no `includeSubDomains`.
* `.github/workflows/gate.yml`, deploy job: a step that starts the compose pair with a one-day test certificate and checks from
  the runner that 443 sends the header and that 8765 does not answer.
* `deploy/README.md`: why each (RFC 6797 §6.2, §7.2, §8.1.1, §8.3 quoted), the checks-from-outside table gets the header and a
  "no plain-HTTP copy" row, `TLS_DIR`'s row says what 8765 does.
* `deploy/check_equivalence.sh`: its sed follows the template's `${HTTP_LISTEN}`.

Removed: the plain-HTTP copy of the page on a host that serves TLS. Added: one substituted variable, one map, one header.

## Why loopback in the container rather than a redirect or a compose variable

Compose cannot publish a port on a condition, so "publish 8765 on loopback when 443 is served" would be a second variable the
operator must remember. A redirect needs `TLS_PORT` inside the container (podman runs 443 on 8443) and keeps a listener open for
no reader: WebTransport needs a secure page, so nobody is sent to 8765 off the host. Listening on the container's loopback is
decided by the same test that turns 443 on, in the same place.

## The local, certificate-free path

Unchanged: no `TLS_DIR` gives `listen 8765` as before. The deploy job's two `check.mjs` runs on `http://127.0.0.1:8765/`
(before the new step) prove it, as does `check_equivalence.sh --local`.

## Checked (2026-12-06, cloud container, x86-64, Docker 29.9.3)

The pinned `nginx:1.29-alpine` image, the template and entrypoint mounted, a self-signed P-256 certificate for 127.0.0.1,
published on loopback ports:

| tree | certificate | 8765 from outside | HSTS on 8765 | 443 | healthcheck inside | visit report (hop) |
| --- | --- | --- | --- | --- | --- | --- |
| this branch | yes | reset (56) | none | 200, `max-age=31536000` | ok | 204, kept |
| this branch | no | 200 | none | no TLS | ok | 204 |
| parent `972b5fe3b` | yes | **200** | none | 200, **no header** | ok | 204 |

The parent row is the mutant: both checks of the new CI step fail on it. `check_equivalence.sh --local` (nginx 1.24 from
Ubuntu): equivalent on 19 paths, 27 hidden.

The whole compose pair, both images built here from this branch (`REGISTRY=mirror.gcr.io/library`, `MEMLOCK=8388608
NOFILE=20000`, the smoke series): without `TLS_DIR` 8765 answers 200 and both services are healthy; with a one-day test
certificate, the new CI step's two checks pass (the header on 443; 8765 reset). With the web image rebuilt from the parent's
`deploy/nginx`, both fail; restored, both pass.

Not run: a real name and a browser that notes the policy; a host firewall.
