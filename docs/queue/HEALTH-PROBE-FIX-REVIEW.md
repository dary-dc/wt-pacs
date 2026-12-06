state: done
started: 2026-12-06 07:21 UTC
heartbeat: 2026-12-06 07:40 UTC
by: 11BKBEmY
outputs: findings in this file; gate log HEALTH-PROBE-FIX-REVIEW/gate-quick.log; the fix's mutants HEALTH-PROBE-FIX-REVIEW/fix_mutants.py; nothing pushed to `claude/health-probe`; not merged (RELEASE-V0-GATHER carries the branch)
## Resume

Done 2026-12-06 07:40 UTC, no blocker. Nothing left to resume. RELEASE-V0-GATHER carries `claude/health-probe` at `8506b0795`.

## Result

Read: `claude/health-probe` `c7d5f99f0..8506b0795` (4 commits, 4 files: `series-probe.rs` +8/-3, `tests/probe.rs` +28/-3,
`deploy/README.md` §Health one sentence, `docs/lines/release.md`), by a session that wrote neither HEALTH-PROBE nor its fix.
**No blocker. B1 closed.** Nothing else changed: `git diff c7d5f99f0 8506b0795` touches only those four files, and only for B1.

* **The fix.** An `--addr` whose IP is unspecified is dialled at `127.0.0.1` or `::1` with its port; any other address as given.
* **The four combinations by hand** (*measured*: debug build at `8506b0795`, one cloud container, loopback, port 14433, a P-256
  self-signed leaf): server `--bind` 0.0.0.0 or 127.0.0.1, probe `--addr` 0.0.0.0:14433 or 127.0.0.1:14433: all four exit 0 (the
  review's table had two exit 1). Control: no server, probe at 0.0.0.0:14433, exit 1 ("no handshake in 1500 ms").
* **The rendered compose line**: `PUBLISH_ADDR=0.0.0.0 docker compose -f deploy/compose.yml -f deploy/compose.host.yml config`
  (Compose v5.7.1) renders `series-probe --addr 0.0.0.0:4433 --cert-pem /certs/serving.pem` for `server`, and `:4434` for `exact`
  with `--profile '*'`: the command the table above passes. **Not run in the image** (no Docker daemon started here); the chain from
  a passing probe to `web` starting is compose's `depends_on: service_healthy`, as the review said.
* **The new test fails without the fix**: the fix reverted (`let remote = args.addr;`), `the_probe_reaches_a_server_bound_to_every_address`
  FAILED at its assert (`probe.rs:126`), 4 others pass.
* **The fix's mutants** (`fix_mutants.py`, `cargo test --test probe`): R1 reverted, R2 always the loopback, R3 the loopback at port 0,
  R4 the condition inverted, R5 the v4 branch given the v6 loopback: **killed**. R6 the v6 loopback written v4: **survives**, as the
  fix's F6 (no IPv6 here: `--addr '[::]:14433'` exits 1 with "Address family not supported by protocol (os error 97)").
* **HEALTH-PROBE's six mutants** (`HEALTH-PROBE/mutants.py`): M1-M5 killed, M6 survives (equivalent), as reported.
* **Tests**: `cargo test -p series-server --test probe` 5 of 5. **Gate** `scripts/gate.sh --quick` at `8506b0795`: GATE OK in 626 s,
  57 steps, browser steps run; skipped only as the gate names them (ingest's build, native, stacks, DICOM, Firefox, nginx, the
  decoders' rebuild). Prerequisites installed first (README §Prerequisites; Playwright 1.63 preinstalled, not the pinned 1.56.1).

**Minors** (none blocks):
* n1: R2 is killed by `start_server_bound`'s readiness loop (`probe.rs:64`, after 40 tries, about 50 s), not by the test's own
  assert; it still fails, only slowly and with "the server never answered a probe".
* n2: the IPv6 branch stays untested (R6 survives) and m1 (an IPv6 `PUBLISH_ADDR` rendered unbracketed) stays open; both
  unreached while the README says no AAAA.
* n3: m2 (the probe's ALPN answered before admission) is still for RELEASE-V0-GATHER, where `claude/endpoint-admission` meets this.
* Outside this branch: the debug build warns once on `AsyncFd::with_interest` being deprecated (`server/src/media/uring_reader.rs:41`),
  untouched here.

**Fixtures and limits**: `fixtures/us_cine_smoke`; one cloud container, loopback only, debug build; no IPv6, no image run, no real host.

**For the owner, in plain words.** The previous review found that the new health check could never pass on a server told to listen on
"every address" (0.0.0.0), because 0.0.0.0 is not an address you can send a packet to, so the web page would never have started on such
a host. The fix makes the check call the machine's own local address in that one case. I checked it independently: I started a real
server each way and called it each way, and all four combinations now pass, while a check with no server still fails as it should. I
also undid the fix and watched the new test fail, broke the fix five other ways (five caught, one not, the IPv6 case, which this
machine cannot test), and re-ran the earlier checks of the probe itself. The full quick gate is green. Nothing else changed. Your open
choice from HEALTH-PROBE (what restarts a frozen server, option (a)) still waits for you.
