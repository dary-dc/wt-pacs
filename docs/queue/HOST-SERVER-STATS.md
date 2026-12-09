# HOST-SERVER-STATS

state: done
started: 2026-12-09 03:37 UTC
heartbeat: 2026-12-09 05:16 UTC
by: dz2pYvAu
outputs: claude/host-server-stats badd75039 (from claude/release-v0 1eb506963: d8c177f07 code and tests, badd75039 docs); no PR (none named), nothing merged
## Resume
2026-12-09 03:37 UTC: claimed. Next: read the brief (docs/queue-2026-12-09.md), docs/lines/transport.md §Open, the lab deploy's
job and the server's session code on claude/release-v0; then the per-session stats, off by default, tests.
2026-12-09 03:47 UTC: read. The sampler exists, lab-only: lab/server-telemetry/src/path.rs (series-server's `telemetry` feature,
`WTPACS_PATH_TELEMETRY`), rtt, min rtt, cwnd, lost packets and bytes, sent packets, a row a second, none after close. Plan on
claude/host-server-stats (from claude/release-v0 1eb506963): (1) the sampler adds sent bytes, a wall-clock stamp and one closing
row a session (a session shorter than the interval leaves none today); (2) the Containerfile takes SERVER_FEATURES (empty by
default), image.yml also pushes wt-pacs-server-lab built with `telemetry`; (3) deploy.sh `stats` deploys that image with the
sampler on, rows in the container's /tmp; a job path-stats.sh moves them into $RESULTS; (4) tests: sampler, runner_test for the
scripts; gate --quick.
2026-12-09 04:12 UTC: d8c177f07 pushed: path.rs (sent_bytes, unix_ms, closed; sample_until_closed), two server tests
(telemetry feature), Containerfile SERVER_FEATURES, image.yml's `<sha>-stats` tag, deploy.sh `stats`, lab/host/compose.stats.yml,
lab/host/path-stats.sh, two runner_test.py tests (pass). Running: `cargo test -p series-server --features telemetry` on the two
tests. Next: mutants, the absence check, docs (telemetry-server-pipeline.md §Path sampling, lab-host.md §5, transport line),
gate --quick, done.
2026-12-09 04:22 UTC: the two server tests pass (`cargo test -p series-server --features telemetry -- a_session_shorter
the_close_is`); mutants M1-M4 of path.rs and M5-M8 of deploy.sh and path-stats.sh all killed; compose config merges the overlay;
docs at badd75039. Running: `scripts/gate.sh --quick` then `server/scripts/check_telemetry_absent.sh` (logs in the scratch dir;
if stalled, rerun both from the branch). Next: result, line doc, done.
2026-12-09 04:31 UTC: server/scripts/check_telemetry_absent.sh OK on the branch. The gate stopped at its prerequisites (a fresh
worktree has no WASM client): running README §Prerequisites (wasm target, wasm-pack 0.15.0, fetch_openjph, fetch_xxh3,
client/transport/wasm/build.sh, cargo-audit 0.23.0), then `scripts/gate.sh --quick` again. If stalled: those commands, then the gate.
2026-12-09 04:52 UTC: prerequisites built; the gate's second run stopped at `ingest/coded-frames/merge_test.py` (no `xxhash`
in this container, an environment gap, not the diff); `pip install --require-hashes -r ingest/requirements.txt`; third run of
`scripts/gate.sh --quick` running.
2026-12-09 05:16 UTC: `scripts/gate.sh --quick` green on badd75039 (skipped: by --quick the decoders' rebuild and the absence
checks, the absence check run alone and OK; by the container: the native painter and window, the stacks end to end, the ingests
compared, DICOM to .sbnd, optimal quality, the cross-codec arm and Firefox, the nginx check). Done.
## Result

* **Built** on `claude/host-server-stats`: the lab path sampler (`lab/server-telemetry/src/path.rs`, series-server's `telemetry`
  feature, `WTPACS_PATH_TELEMETRY`) now writes per session, besides RTT, min RTT, cwnd, congestion events, lost packets and
  bytes and sent packets, the UDP bytes sent (`sent_bytes`, retransmissions included), a wall clock `unix_ms`, and one row at
  the close, `closed: true`, holding the session's totals (before, a session shorter than the 1 s interval left no row, and
  every session lost its last interval). The image workflow also pushes `wt-pacs-server:<commit>-stats` (the server with
  `telemetry`, `SERVER_FEATURES` build arg, empty by default); `lab/host/deploy.sh <commit> stats` runs it with
  `lab/host/compose.stats.yml` (the sampler on in both servers, rows in each container's /tmp, out of nginx's reach);
  `lab/host/path-stats.sh` renames each server's file and returns it as `$RESULTS/server.jsonl` and `exact.jsonl`.
* **Checked** (4-core cloud container, loopback, the server's test fixture of 4 frames): two server tests (a session shorter than
  the interval leaves exactly one closing row equal to quinn's final `udp_tx.bytes` and `sent_packets`; at 50 ms the closing row
  is last and alone, bytes never decrease); two runner tests (the `-stats` tag and the overlay only with `stats`, other words
  refused; the rows read only after the rename). Mutants: 8 of 8 killed (no closing row, wrong `sent_bytes`, `closed` never set,
  close not awaited; the stats tag, the overlay, any word taken, read-then-truncate). The product's default binary carries none
  of it (`server/scripts/check_telemetry_absent.sh` OK). **Not run**: no image was built here and nothing ran on the host; the
  `-stats` image exists only once `image.yml` runs on `claude/release-v0` carrying this branch. Limits: a result holds 1 MiB,
  about 3 000 rows (**derived**, ~330 B a row), so collect after each measuring run; only the server's side of the path.

**For the owner, in plain words.** The server already had, in its lab build only, a recorder that every second writes down what
the QUIC library knows about each connection: the round trip time, how much it allows in flight, how many packets it sent and
lost. It had two holes: a session shorter than a second left nothing, and the last second of every session was missing. Now
each session also leaves one line when it ends, with its totals, plus the bytes it sent and the clock time to match it with a
client's run. On the lab host you deploy with `stats` to get that build (the product build stays without it, as a test
checks), and a job hands back the lines after a measurement. This gives the transport questions the server's own view of a
real link, which was the missing piece named in the transport notes; the browser's side is still not visible. Nothing has run
on the host yet: it needs this branch in the release branch first, so the image is built.
