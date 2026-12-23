# Option C in the lab: one session, the exact frame ranked first

Ported from `claude/exact-race-run` at `6941f78f6` (where this README holds its floors, predictions and first runs) for
the one-connection trial: [`docs/client/evidence/one-connection-for-both-series.md`](../../docs/client/evidence/one-connection-for-both-series.md).
Changed in the port: the relay's connections to the series' servers take the product's default transport (BBR) too.

```
                         one QUIC connection, one congestion window
 page ─ view downloader (owner) ══ WebTransport ══ relay ── view series' server (4433)  ┐ loopback
        exact downloader (guest) ─┘ BroadcastChannel  │  └─ exact series' server (4434) ┘
                                                      └ exact media streams at a quinn priority above the view's
```

* **relay** (`src/main.rs`, `one-session-relay`): the one peer the page dials. At a session's accept it dials both
  servers (the view's with the session's query, so the opening fill rides through); each control stream the page opens is
  joined to a new one on the server its first byte names (0 the view, 1 the exact); each media stream a server opens is
  relayed on a page stream that starts with that byte, the exact ones at `--exact-rank` (1) over the view's 0.
* **session module** (`one-session.ts`, built to `dist/session.js`): served in place of
  `client/transport/ts/dist/session.js`. The view downloader's session owns the WebTransport; the exact downloader's,
  dialled at a URL whose query has `one=exact`, is its guest over a `BroadcastChannel`.
* **runner**: `lab/exact-pauses/run.mjs`, arm `C`.

What a product C would be and this is not: the series named inside the product's wire and one server session holding
both stores (here the relay holds two server sessions); no guest hop (one worker would hold both series); no relay hop.

```bash
lab/exact-race/build.sh    # the relay into target/release, the module into lab/exact-race/dist
```
