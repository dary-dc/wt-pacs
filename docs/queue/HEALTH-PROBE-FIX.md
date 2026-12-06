state: done
started: 2026-12-06 06:37 UTC
heartbeat: 2026-12-06 07:01 UTC
by: 7cjJq6dD
outputs: claude/health-probe 8506b0795 (from c7d5f99f0): failing test 0a5e7e272, fix f90682bce, deploy/README.md §Health 5b9140a16, docs/lines/release.md 8506b0795; gate log docs/queue/HEALTH-PROBE-FIX/gate-quick.log; no PR, not merged (RELEASE-V0-GATHER carries the branch)
## Resume

Done. HEALTH-PROBE-FIX-REVIEW is next (its brief in docs/queue-2026-11-30.md).

## Result

**B1 closed.** `series-probe` now dials an unspecified `--addr` (`0.0.0.0:<port>`, or `[::]:<port>`) at the loopback of the same
family and port; any other address is dialled as given (`server/src/bin/series-probe.rs`, 6 lines).

* **Test first**: `the_probe_reaches_a_server_bound_to_every_address` (a real server `--bind 0.0.0.0`, probed at `0.0.0.0:<port>`)
  committed alone at `0a5e7e272` and failing there (*measured*: 3 passed, 1 failed at its assert); passing at `f90682bce`. A second,
  `the_probe_dials_a_specified_address_as_given` (Linux only: a server bound to 127.0.0.2 alone, probed there), keeps a fix that
  always dials the loopback from passing.
* **The rendered compose line**: `PUBLISH_ADDR=0.0.0.0 docker compose -f deploy/compose.yml -f deploy/compose.host.yml config` renders
  `series-probe --addr 0.0.0.0:4433` (and 4434 for `exact`). The review's table re-run on the debug build, port 14433, one cloud
  container, loopback (*measured*): server bound 0.0.0.0 or 127.0.0.1, probed at 0.0.0.0 or 127.0.0.1, all four exit 0 (the review had
  two exit 1). Not run in the image: no Docker daemon was started here; the chain to `web` starting is compose's `depends_on`, as the
  review says.
* **Mutants** of the fix, `cargo test --test probe`: F1 no substitution, killed; F2 always the loopback, killed (by the new 127.0.0.2
  test); F3 the loopback at port 0, killed; F5 the families swapped, killed (three tests); **F4 survives** (the v4 loopback written
  127.0.0.2: equivalent on Linux, where a wildcard-bound server answers all of 127/8); **F6 survives** (the v6 loopback written v4:
  the IPv6 path is untested, this container has no IPv6, as the review found). HEALTH-PROBE's `mutants.py` re-run: M1-M5 killed,
  M6 survives, as reported.
* **Gate** `scripts/gate.sh --quick` green in 594 s at `5b9140a16` with the README's prerequisites installed (wasm-pack 0.15.0, the
  wasm32 target, openjph, hash-wasm, ingest's venv); its skips are listed at the log's end. `scripts/comment_budget.sh` ok.
* **m1** (an IPv6 `PUBLISH_ADDR` unbracketed in compose) does not fall out of this change: still open, unreached while there is no
  AAAA. m2 and m3 not taken (optional): m2 belongs where admission and this branch meet (RELEASE-V0-GATHER).
* Fixtures and limits: one cloud container, loopback only, the debug build, `fixtures/us_cine_smoke`; no IPv6, no image run.

**For the owner, in plain words.** The health check could not call "0.0.0.0", the setting that means "listen on every address",
because that is not a place you can send a packet to; on a host set up that way the check would fail forever and the web page would
never start. Now, when the setting is "every address", the check calls the machine's own local address instead, which a server
listening everywhere always answers. I wrote a test that reproduced the failure before changing anything, then the fix, and tried
all four combinations by hand: every one passes now. Nothing else about the check changed, and your open choice from HEALTH-PROBE
(what restarts a frozen server) is untouched.
