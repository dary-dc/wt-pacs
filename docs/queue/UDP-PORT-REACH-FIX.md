state: done
started: 2026-12-07 13:42 UTC
heartbeat: 2026-12-07 13:45 UTC
by: iqSR6Ukg
outputs: `docs/queue/UDP-PORT-REACH.md` §Correction (2026-12-07), the retracted lines struck in place; `docs/queue/V0-INVENTORY.md` §1's ports line; nothing built (work ledger `52aaf05b3` and the next commit)
## Resume
Done 2026-12-07 13:45 UTC. Nothing owed by this row; UDP-PORT-REACH-FIX-REVIEW is next.
## Result (2026-12-07 13:45 UTC)

Closed B1, B2 and n1-n4 of `UDP-PORT-REACH-REVIEW.md` in `docs/queue/UDP-PORT-REACH.md` §Correction, code read at
`claude/release-2026-12-07` (`972b5fe3b`), six sources added and quoted (nginx proxy and WebSocket docs, the Docker CLI's
`host-gateway`, capabilities(7), the firewall page re-read). Fixtures: none; nothing run.

* **B1** (*read*, *derived*): published mode needs no server or client change: host `443/udp` to the container's 4433, host TCP
  4433 removed, `--websocket` added, one nginx `location /id/` to `https://server:4433` (TLS upstream, unverified by default),
  one substituted name, `EVERY_SERIES`. Host mode collides on TCP 443 (`server.rs:85`): H1 drop the WebSocket, H2 web on the host
  network plus a WebSocket port flag, H3 web published plus the flag and a bridge path that fails for loopback `PUBLISH_ADDR`.
  New point: nginx cuts a tunnel idle 60 s and the server never pings, so the timeouts must be raised or the server ping.
  Binding 443 as uid 10001 needs file capabilities or the sysctl; `cap_add` alone may not reach a non-root process (*derived*).
* **B2**: retracted. The firewall page makes a UDP-443-only block its **default** (*sourced*). 443 against 4433 is a trade
  with no shares published; the order is the WebSocket on TCP 443 first, the page's own fallback (T6), then the port after a trial.
* n1 struck, n2 clients against networks said, n3 ufw in host mode only, n4 the README rule. The owner's paragraph replaced.

**For the owner, in plain words.** The port study's two mistakes are corrected. Putting our backup connection behind the web
server on 443 is a few lines of setup in the standard deploy, and needs a small server change in the host-network deploy, because
the server opens its backup on its main port's number. Moving the main connection to UDP 443 is a trade: it helps on strict
firewalls that only open the usual web ports and hurts on firewalls that block UDP 443 on purpose (one does it by default). So the
backup moves first, the page learns to switch to it by itself, and the main port moves only after a try on a real network.
No owner decision is asked: the port change is the release after V0's, and the host is the owner's.
