state: done
started: 2026-12-06 05:42 UTC
heartbeat: 2026-12-06 06:14 UTC
by: n2N4NDcS
outputs: `claude/health-probe` (from `claude/cert-renewal` a985c55f9) at c7d5f99f0; no PR (the brief names none; RELEASE-V0-GATHER or the review opens one); not merged; gate log HEALTH-PROBE/gate-quick.log; mutants HEALTH-PROBE/mutants.py
## Resume

Done. HEALTH-PROBE-REVIEW is next: read `a985c55f9..c7d5f99f0` on `claude/health-probe`.

## Result

1. **The probe.** `series-probe` (`server/src/bin/series-probe.rs`, about 100 lines): a QUIC handshake to the server's own address
   on a third ALPN, `wt-pacs-probe`, trusting only the leaf in `/certs/serving.pem` (a link `server-start.sh` points at the minted
   or the supplied certificate, so a 90-day certificate passes), 1.5 s to finish, then a clean close. The server answers it in
   `handle_incoming` by finishing the handshake and closing, with no log line (6 lines). compose's healthcheck is the probe on
   `server` and `exact`, and under `compose.host.yml` at `PUBLISH_ADDR:4433` and `:4434`; both Containerfiles ship the binary.
   Removed: the `test -s dev-transport.json` check, which a hung server passes.
2. **Tests** (`server/tests/probe.rs`, a real `series-server` process): stopped by SIGSTOP, the probe fails within its timeout and
   passes once resumed; a probe leaves no log line; a probe given another certificate fails. `deploy/server_start_test.sh` checks
   the link for both certificates.
3. **Mutants** (`HEALTH-PROBE/mutants.py`): killed: the ALPN not offered, the server's probe branch removed, a probe that passes
   without a handshake, a verifier that trusts any leaf, no timeout. **Survives, equivalent**: the server dropping the connection
   instead of awaiting the handshake's end (the client's handshake completes on the server's first flight either way).
4. **In the image** (*measured*, `docker compose up server`, Docker 29.9.3, one cloud container): healthy 4 s after start with the
   minted certificate and with a supplied 90-day one; the server SIGSTOPped from the host: unhealthy after 53 s (15 failures, each
   2 s after the last one's 1.5 s timeout), **never restarted**; resumed: healthy in 3 s; the server's log unchanged across ~40 probes.
5. **Costs** (*derived*): a process start and one loopback handshake every 2 s; nothing logged; the image a few MB larger.
   **Misses**: the frame path (store reads, io_uring, a session stuck mid-serve), WebTransport's HTTP/3 layer, the WebSocket
   listener, the port as seen from outside (§The checks from outside covers that).
6. **What restarts it: nothing, today.** Docker's restart policies key on exit (quoted verbatim in `deploy/README.md` §Health, with
   the HEALTHCHECK reference's definition of unhealthy, read 2026-12-06). Options, none built: (a) the start script runs the probe
   beside the server and kills it after N failures, so `restart: unless-stopped` restarts the container (smallest, no socket);
   (b) a host timer restarting what `docker ps --filter health=unhealthy` lists; (c) a watcher container with the Docker socket
   (root on the host). **For the owner: (a), yes or no.**
7. **Gate**: `scripts/gate.sh --quick` at `c7d5f99f0`: GATE OK in 647 s, 57 steps, browser steps run; skipped as the gate names
   them (ingest, native, stacks, DICOM, Firefox, nginx's check, the decoders' rebuild and absence checks). Prerequisites installed
   first: wasm-pack, the wasm32 target, the WASM client, openjph, xxh3, Python xxhash.
8. **Fixtures and limits**: the committed `us_cine_smoke` series; one cloud container, loopback only; one hang shape (a whole
   process stopped), not a stuck task inside a running one; no real deployment host, no real certificate authority.
9. **For the owner, in plain words**: until now Docker called the server healthy as soon as a file existed, so a frozen server
   still looked fine. Now, every 2 seconds, a tiny program inside the container opens a real encrypted QUIC connection to the
   server and closes it; if the server cannot complete that within 1.5 seconds fifteen times in a row (about 50 seconds), Docker
   marks it unhealthy. I froze a real server in its container and watched exactly that happen, and watched it turn healthy again
   when unfrozen. It costs almost nothing and writes nothing to the logs. Two limits: it proves the server is alive, not that
   every frame path works; and Docker does not restart an unhealthy container by itself, so today the status is only visible
   (and holds the web page's first start). The smallest fix is to let the start script restart the server itself after repeated
   failures; that is your call.
