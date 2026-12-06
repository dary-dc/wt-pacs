state: done
started: 2026-12-06 06:26 UTC
heartbeat: 2026-12-06 06:31 UTC
by: 99jNgB9F
outputs: findings in this file; not merged; nothing pushed to `claude/health-probe`; HEALTH-PROBE-FIX and HEALTH-PROBE-FIX-REVIEW appended to docs/queue-2026-11-30.md
## Resume

Done, one blocker. HEALTH-PROBE-FIX is next (its brief in `docs/queue-2026-11-30.md`), then HEALTH-PROBE-FIX-REVIEW.

## Result

Read: `claude/health-probe` `a985c55f9..c7d5f99f0` (5 commits, 15 files), at its tip, by a session that wrote none of it.

**B1 (blocker): the probe can never pass on a host that binds `0.0.0.0`, so the page never starts there.** `deploy/README.md`
tells a host to set `ADDR=203.0.113.7 # ... 0.0.0.0 for every one` (line 14) and, behind one-to-one NAT, "bind the private one, or
`0.0.0.0`" (line 123). Under `compose.host.yml` (the decided deploy) the healthcheck is `series-probe --addr
${PUBLISH_ADDR}:4433`; `PUBLISH_ADDR=0.0.0.0 docker compose -f compose.yml -f compose.host.yml config` renders `--addr 0.0.0.0:4433`
(and `0.0.0.0:4434` for `exact`). *Measured* (debug build of both binaries at `c7d5f99f0`, one cloud container, loopback, port
14433):

| server `--bind` | probe `--addr` | exit | stderr |
| --- | --- | --- | --- |
| 0.0.0.0 | 0.0.0.0:14433 | 1 | `series-probe: invalid remote address: 0.0.0.0:14433` |
| 0.0.0.0 | 127.0.0.1:14433 | 0 | |
| 127.0.0.1 | 0.0.0.0:14433 | 1 | the same |
| 127.0.0.1 | 127.0.0.1:14433 | 0 | |

quinn refuses an unspecified remote before sending anything, so 15 failures mark the server unhealthy, and `web` (`depends_on:
server: { condition: service_healthy }`) never starts: the deploy that worked with the file check now serves no page. Not run in the
image here (no Docker daemon in this container); the compose rendering and the binary's exit are measured, the chain between them is
compose's documented `depends_on`. HEALTH-PROBE-FIX closes it.

**Minors.**
* m1: an IPv6 `PUBLISH_ADDR` renders `--addr 2001:db8::7:4433`, which no `SocketAddr` parses (it needs brackets); the README says no
  AAAA today, so it is not reached. `--addr '[::]:14433'` fails too ("Address family not supported", this container has no IPv6).
* m2: the probe's ALPN is offered on the public port, so anyone can make handshakes the server does not log (a failed one still logs
  `session ended`, seen here). It serves no data and costs what any handshake costs; when `claude/endpoint-admission` and this
  branch meet (RELEASE-V0-GATHER), the probe's branch in `handle_incoming` should sit behind the admission rule, not before it.
* m3: the six mutants and the README's measured 53 s cover one hang shape (the whole process stopped), as the Result says.

**Checked and holding.**
* Tests: `cargo test -p series-server --test probe`, 3 of 3 pass; `cargo test -p series-server` whole, every suite ok (153 unit
  tests and the integration suites); `deploy/server_start_test.sh` "all tests passed"; `scripts/comment_budget.sh` ok.
* Mutants: `HEALTH-PROBE/mutants.py` re-run, M1-M5 killed and M6 survives, as reported. One more here: a `warn!` in the probe's
  branch is killed by `a_probe_is_not_logged`.
* A supplied full chain (leaf then CA in `cert.pem`, as the README's `fullchain.pem` copy gives): the probe given that file passes;
  given the CA alone it fails with `UnknownIssuer` (*measured*, same container). The probe compares the first certificate only.
* A renewal (`deploy/renew.sh`, CERT-RENEWAL) copies the new pair to the file the link names and restarts the servers, so a probe
  between the copy and the restart can fail; 15 retries over about 50 s cover it (*derived*, not run).
* The gate was **not** re-run here: its browser and decoder prerequisites (wasm-pack, the wasm32 target, openjph) are not installed in
  this container, and the change touches no client file; HEALTH-PROBE's `gate --quick` log at the same commit is green. The fix's
  review runs it.

**For the owner, in plain words.** The new health check is a good idea and works: it really opens a tiny encrypted connection to the
server and notices when the server freezes, which the old file check could not. But it has one hole that would stop a real deploy. Our
deploy instructions say that on some hosts the server should listen on "every address", written 0.0.0.0. The health check reuses that
same setting as the address to call, and the network library refuses to call 0.0.0.0, because it is not a real destination. So on
such a host the check fails forever, Docker marks the server unhealthy, and the web page, which waits for a healthy server, never
starts. I tried exactly that combination and saw the refusal. The fix is small (call the local address when the setting means "every
address") and is queued as HEALTH-PROBE-FIX, with a test that reproduces this first. Your open choice from HEALTH-PROBE (what restarts
a frozen server; option (a), the start script) is unchanged by this review.
