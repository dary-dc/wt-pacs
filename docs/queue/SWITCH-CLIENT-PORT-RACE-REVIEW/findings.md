# SWITCH-CLIENT-PORT-RACE-REVIEW: findings (2026-12-24, blind: this session wrote none of the work)

Reviewed: `claude/native-shared-switch-parts` `9926a3b53..a8119b19f` (PR 788) and `docs/queue/SWITCH-CLIENT-PORT-RACE/` at `cc73b14d4`.

* **Nothing else changed.** The two commits touch `docs/native/evidence/shared-switch-parts.md` §7.4 (corrected in place,
  the *derived* "not shown" replaced by the measured collision) and `docs/lines/native.md`; no code.
* **The race shown, rerun.** `force-taken.patch` applied on `9926a3b53`, debug build, one cloud container (4 CPUs,
  loopback), `a_dark_path_changes_once_per_silence` alone, the three arms interleaved in a seeded order
  (`forced-interleaved.txt`). *Measured*: port taken by another server, `UnknownIssuer` 4 of 4; by a plain socket, the
  handshake "timed out" 4 of 4 (30.02 s each); untaken, 0 of 4 failed. Each forced run logged the server's bind failing
  with "Address already in use". Same outcome as the row's 3 of 3 runs, and the two messages the earlier rows saw.
* **Counts recomputed** from `show-runs.tsv`: 54 suites, 1 242 servers, 0 bind failures, port 37673 printed by two suites
  in round 4, 4 suites failed, all on `a_frame_slower_than_the_silence_is_no_change`. These match the Result and §7.4.
* **The server cannot give the port back, read in code.** `server/src/transport/server.rs:84` `run_server(config, stop)
  -> Result<()>` loads the identity and calls `build_endpoint` (`:281`), which binds the UDP socket itself; nothing public
  takes a socket or returns the bound address. So the brief's first two forms are not available to the lab; the
  appended SERVER-BOUND-ADDRESS is the simplest fix, and its brief's claims hold (`client/native/src/transport.rs:309`
  and `server/tests/probe.rs:49` probe the same way).
* **The before/after rounds and the mutant** of the brief do not apply: no code changed. Agreed.

Minor (no fix row, §Rules of this file):
* m1. The row's `forced.txt` ran its arms in blocks (server ×3, socket ×3, none ×3), not interleaved. The rerun here
  interleaves them and agrees, so the verdict stands.

Fixtures and limits: one cloud container, loopback, debug build, a forced collision (a stand-in for a natural one, which
was not caught in 54 loaded suites); no phone, no lab host.

Ready to merge: `claude/native-shared-switch-parts`, `a8119b19f`.
