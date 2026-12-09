state: done
started: 2026-12-09T06:36Z
heartbeat: 2026-12-09T07:10Z
by: RiRXP151
outputs: claude/host-arms at 91b0b60fe (from claude/release-v0 1eb506963, claude/host-server-stats merged at ea2c08082): 091d9ffda, f501bfb89, 44e638d61, 6ae472f28, 91b0b60fe; no PR (none named); not merged
## Resume

Claimed 2026-12-09T06:36Z. Next: read the brief, `docs/queue/TRANSPORT-HOST-PROGRAM.md` §Program and its FIX, the lab host's job files
on `claude/release-v0` (`lab/host/`, the net-check side, the image workflow), then build on `claude/host-arms`.

2026-12-09T06:41Z: pushed ea2c08082 (claude/host-server-stats merged --no-ff: reviewed, no blocker open; the -stats tag lives there) and
091d9ffda (the -stats image built with `telemetry lab-levers`, its test in runner_test.py and a gate step; W made usable under
--root: the send window's two frames computed per session from its own series, tested, 3 mutants killed). Next: lab/host/arms.sh
(+ arms.py, tests), then the net-check side (rounds for a length, UTC ms stamps, RcvbufErrors, J1/J3 jump timing) and the reader.

2026-12-09T06:48Z: pushed f501bfb89 (lab/host/arms.sh + arms.py + arms_test.py, 7 mutants killed), 44e638d61 (lab/net-client/jump.mjs,
rounds.mjs `cell` and `minutes` with stamp lines, assign.py + assign_test.py, 5 mutants killed; jump.mjs smoke-run against a
local server on a 24-frame series packed from client/contract/frames/grey-16.j2c), 6ae472f28 (docs). Next: scripts/gate.sh
--quick on the tip (running), then the result and plain words here, HOST-ARMS-REVIEW is already in the table.

2026-12-09T06:52Z: pushed 91b0b60fe (SIGTERM puts the deploy back, tested and mutated). The first gate stopped at a prerequisite (no WASM client in this container); toolchain installed, built, `scripts/gate.sh --quick` re-running on 91b0b60fe. Next: its verdict, then the Result.

2026-12-09T07:10Z: done. `scripts/gate.sh --quick` green on 91b0b60fe (this container, after installing the WASM toolchain, the decoder vendor and python xxhash; 13 steps skipped by name: cargo-audit, the ingest build, Firefox, Mesa, nginx, the fetched stacks, the --quick rebuild and absence checks). Next: HOST-ARMS-REVIEW.

## Result

1. **Built, on `claude/host-arms`** (from `claude/release-v0` 1eb506963; `claude/host-server-stats` merged `--no-ff` at
   ea2c08082 because the `-stats` tag lives there, reviewed with no blocker open): `lab/host/arms.sh slot_s=<s> blocks=<n>
   [stats] <arm>...`. It switches two or three server arms on the host's clock, inside one job: ABBA for two arms, a Williams
   square and its mirror for three. An arm takes only flags from an allowlist (`--congestion`, `--initial-window-bytes`,
   `--send-window-follows-cwnd`, `--stream-mode`). For every slot, each running server is recreated with its deployed
   command plus the arm's flags. The switch log `$RESULTS/switch.jsonl` records arm, flags, and start and end in UTC ms. With
   `stats`, each slot's path rows are kept. The deploy is put back at the end, after a failure, and after the runner's SIGTERM.
2. **The two per-series flags**: `--send-window-follows-cwnd` is **made usable** under the deploy's `--root`. Its two
   frames are now sized for each session from that session's series, not once for one series. `--force-pool-reads` is not in
   the allowlist, so it stays refused under `--root`. `--stream-mode per-frame-asks-first` already parsed under `--root`.
3. **The lab tag** (TRANSPORT-HOST-PROGRAM-FIX's B1): image.yml builds the `-stats` server with `SERVER_FEATURES="telemetry
   lab-levers"`, and the product's tag is unchanged. Tests: `runner_test.py` reads the features out of image.yml. A new gate
   step builds that same feature combination and runs `lab_lever_arms_parse_under_root`, which parses `--stream-mode
   per-frame-asks-first`, `--send-window-follows-cwnd`, `--congestion bbr` and `--initial-window-bytes 38400` together under
   `--root`.
4. **The runner side**: `client/viewer/check.mjs` had no jump timing, so `lab/net-client/jump.mjs` adds ASK-BOUND's J1 and J3
   (to the last frame and to frame 20, 300 ms after frame 0 is shown) and F. It marks `afterFill` when the fill ended before
   the jump. `ask.json` gains `cell` and `minutes`, and each check prints a `stamp` line: t0 and t1 in UTC ms, and the
   runner's UDP `RcvbufErrors` (IPv4 and IPv6) before and after. `assign.py SWITCH_LOG ROWS [--margin-ms 1000]` gives a check
   the arm whose slot holds it whole, with a margin at both ends, and drops every other check with the reason.
5. **Tests, each mutated**: arms_test.py has 6 tests, and 8 mutants each failed one (no restore, no mirror, any flag, a
   value on a boolean flag, no recreate, no wait, flags to `server` only, no SIGTERM handler). assign_test.py has 3 tests,
   and 5 mutants each failed one. The server has 2 tests, and 3 mutants each failed one (`conflicts_with = "root"` back, the
   window for `--series` only, the factor 2 dropped). The image test fails when `lab-levers` is removed from image.yml.
6. **Fixtures and limits**: nothing was run against the host, and nothing holds HOST-LOCK. jump.mjs and rounds.mjs were run
   only against a local debug server, on loopback, in headless Chromium with SwiftShader. The series was 24 copies of
   `client/contract/frames/grey-16.j2c` (160x160): J1, J3 and F all ran, and every jump landed after the fill (`afterFill`),
   as loopback predicts. `fixtures/us_cine_smoke` holds stub frames that the page cannot decode. The time each recreate
   takes (about 10 s, **theory**) and the offset between the host's and the runner's clocks are not measured; the margin is
   what covers that offset. arms.sh was run only against a fake `docker`. The net-check workflow runs from
   `claude/net-check`, so that branch needs these files, and its 60 minutes bound `minutes`.
7. **Gate**: `scripts/gate.sh --quick` green on 91b0b60fe; 13 steps skipped by name (see the Resume); the decoders'
   rebuild and the absence checks were not run (`--quick`).

**For the owner, in plain words**: until now the lab host could compare two server settings only in separate test runs, and
GitHub sends each run through a different region and route, so a difference between two runs could just as well come from
the route as from the setting. This row adds a host job that changes the server's setting by itself while one test run is
going: A, then B, then B, then A, a few minutes each. It writes down exactly when each setting was live. On the test machine,
every check now records when it started and ended, and a small reader sorts each check into the setting that was live. A
check that overlaps a switch is thrown away rather than guessed at. The job can only set four switches: the congestion
controller, the size of the first burst, the send window that follows the congestion window, and ranked streams. Whatever
happens, it puts the server back as it was deployed. The lab image now includes the two lab-only switches. One of them (the
send window) could not run on the lab host's multi-series server before; it now sizes itself to each viewer's series. I also
added a jump timing (jump to the last slice, or to slice 20, while the download is running), which the transport tests need.
Nothing has been measured on the host yet: that is the next rows' job, after the review and the gather. Nothing to decide.
