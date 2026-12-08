state: done
started: 2026-12-08 16:54 UTC
heartbeat: 2026-12-08 16:58 UTC
by: sx47yC4d
outputs: claude/v0-front-door-leaks c42e3c794, from claude/release-v0 77ee2a51e: docs/transport/evidence/origin-rebinding.md (new), docs/transport/evidence/admission.md §2026-12-08, docs/transport/design.md §Decided (two rows), one line each in docs/WIRE.md and deploy/README.md §With podman, rootless, docs/lines/transport.md §In flight. No PR, not merged: the row names none. RELEASE-V0-GATHER-3 lists its decisions; its needs do not name this branch, so the coordinator decides whether the gather merges it after V0-FRONT-DOOR-LEAKS-REVIEW.

## Result

* **m1, DNS rebinding past the default origin rule: documented, not fixed.** *Trace* (`origin.rs` `SameHost`): both
  names compared are the page's, and a hash-pinned certificate is checked by hash, not name, so a rebound name is
  admitted. It reaches only a hash-pinned server on the visitor's own network (a laptop, a LAN host); a public
  authority's certificate stops it, and on a public address `Origin` was never access control. Chromium puts a prompt
  in front of both steps (`fetch()` from 142; WebTransport from 147, an intent's estimate), WICG LNA §5.2 judging the
  address actually connected to. Fix costed (a flag pinning the dialled host, ~10 lines, a test, one shell line;
  `localhost` for `127.0.0.1` then refused unless listed); deferred because a study's access control (ACCESS-OPTIONS)
  closes it too. A certificate-names rule closes nothing: the minted SANs are `localhost` and `127.0.0.1` only.
* **m2, a rewriting port forward: documented, nothing to build.** `podman-run(1)` (quoted): rootlessport leaves "UDP,
  loopback, and same-host connections" with "a rewritten source address", and podman-compose puts services on a
  bridge, so under rootless `podman-compose -f compose.yml` every QUIC reader is one key: 64 sessions for everyone,
  Retry from 32. TCP is kept where nft or iptables exists. Docker's DNAT and `compose.host.yml` are unaffected; the lab
  host uses docker with `compose.host.yml`. QUIC carries no forwarded-for header, so no code fix exists; README gives
  the two ways out (`compose.host.yml`, or `--max-sessions-per-address` = `--max-sessions`).
* **Fixtures and limits**: sources and code read only; no rebinding run, no prompt seen, no podman here, Firefox and
  Safari not read. **Gate**: `scripts/gate.sh --quick` stopped at its prerequisites (no WASM client build in this
  container); its docs steps run by hand: `check_links.py` 0 unresolved, `comment_budget.sh` OK. Docs only.

**For the owner, in plain words.** Two edge cases at the server's front door were checked. First, a hostile website
could in principle trick a browser into reading a series from a server that sits on your own network and uses the
temporary self-made certificate, by pointing one of its own names at your server. Current Chrome asks the visitor's
permission first, and it does not affect a server with a real certificate or one on the internet, which anyone could
read anyway. The real fix is deciding who may open a study, which is already your open question; so V0 documents it
and builds nothing. Second, if someone runs the server with rootless podman the default way, every reader looks
like the same address, so the server would admit only 64 sessions in total. The docs now say so and give two
one-line ways out. V0's own hosts are affected by neither.

## Resume
Done. Next: V0-FRONT-DOOR-LEAKS-REVIEW (a session other than sx47yC4d).
