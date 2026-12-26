# ADR: two programs — nginx for the page, `series-server` for the frames

**Status:** accepted · **Date:** 2026-12-23 · **Whose:** the owner ·
**Evidence:** `docs/design/deploy-from-zero.md` (PR 740, at `aac8a5790`), the deployment read from zero: its §3 compares
the options, its count and sources are there and not repeated here.

---

## Decision

A deployment runs **two programs**: nginx serves the page, its modules, the series list, the metadata and the transport
file; `series-server` serves the frames, over WebTransport and the WebSocket. Neither takes the other's work.

## Why (the owner, 2026-12-23)

* **Each has its own responsibility and request pattern:** the static files once a visit, the frames throughout it.
* **Nothing is gained by writing nginx's work again:** headers, MIME types, revalidation, compression and the visit
  receiver's limits are nginx configuration today and would become product code to write and test. nginx is one part
  less for us to look after.
* **The static side can move on its own:** a balancer or another host can take it, with several transport servers
  behind it, each named in its series' transport file, not proxied (nginx carries no WebTransport).

## Set aside

Each was judged for a goal; each comes back on the condition named.

| option | the goal it was judged for | what brings it back |
| --- | --- | --- |
| A. One binary: page, series and transport on TCP and UDP 443 | the fewest pieces, and both first-visit round trips saved with no hint | a reader cost the two programs cannot remove, such as the page and the transport needing one connection |
| A + B. That binary under systemd, no container | the fewest pieces on a host | as A |
| C. nginx and the server in one container | fewer containers | a host that can run only one container |

Still compared, both keeping two programs (the study's §3 and *Open*): today's two containers trimmed (D), and the two
programs as plain services (B with nginx).

## Consequences

* nginx's HTTP/3 and the transport cannot share UDP 443 on one address (*derived* from socket(7) `SO_REUSEPORT`, provisional),
  so the transport keeps its own port ([`../transport/evidence/udp-443.md`](../transport/evidence/udp-443.md)).
* What nginx does stays in [`../../deploy/nginx/`](../../deploy/nginx/); the gate's equivalence check compares it with
  `server/dev-server.py`.
* A question that reopens one binary first names the reader cost above that the two programs cannot remove.
