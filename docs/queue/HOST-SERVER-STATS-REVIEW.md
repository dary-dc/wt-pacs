# HOST-SERVER-STATS-REVIEW

state: done
started: 2026-12-09 04:47 UTC
heartbeat: 2026-12-09 04:57 UTC
by: EsiPQBg1
outputs: this file; claude/host-server-stats c47ffceea and a5d42aab1 (the line doc) (B1's fix, on top of badd75039); HOST-SERVER-STATS-FIX-REVIEW appended to docs/queue-2026-12-09.md; no PR (none named), nothing merged
## Resume
2026-12-09 04:47 UTC: claimed. Next: read HOST-SERVER-STATS's status file and its branch's diff against claude/release-v0, run its tests and the gate.
2026-12-09 04:48 UTC: diff read (badd75039 against claude/release-v0 1eb506963); runner_test.py passes (3 of its new and old tests shown ok). Running: the -stats server image built as image.yml builds it (dockerd started here; COMPOSE_BAKE=false BUILD_CA=<the proxy CA> REGISTRY=mirror.gcr.io/library SERVER_FEATURES=telemetry docker compose -f deploy/compose.yml build server). Next: the two telemetry tests, mutants, findings.
2026-12-09 04:54 UTC: the -stats image builds (1 min 56 s here) and its sampler writes and path-stats.sh collects closing rows (loopback, the native client with --raw-quic). B1 found: `a_session_shorter_than_the_interval_leaves_its_totals` fails 9 of 30 runs (sent_bytes 46 B short of the final count: the close packet the sampled side sends itself). M1 found: a client that exits without a clean close leaves its closing row 30 s later (3 of 5 sessions). Next: B1 fixed on claude/host-server-stats (the test's claim to one close packet, the doc's clause), 40 runs, mutants; findings; HOST-SERVER-STATS-FIX-REVIEW appended.
2026-12-09 04:57 UTC: B1 fixed at c47ffceea (the test's claim, the doc's clause); 0 of 40 runs fail; the four mutants killed; `cargo test -p series-server --features telemetry` green whole. Done. HOST-SERVER-STATS-FIX-REVIEW appended (the fix is the reviewer's, so another session reviews it).

## Findings

Read: `claude/host-server-stats` at badd75039 against `claude/release-v0` 1eb506963 (12 files, +223 -29), the consumers of the path
rows in `lab/phone/` and `lab/scripts/`, and every claim of HOST-SERVER-STATS' Result against a run.

* **B1 (blocker, fixed here at c47ffceea).** The new test `a_session_shorter_than_the_interval_leaves_its_totals` asserted the closing
  row's `sent_bytes` and `sent_packets` equal to the connection's final counts. It failed **9 of 30** runs (*measured*, this 4-core
  container, nothing else running): the row 46 B short, e.g. 8 728 against 8 774. The cause: the test samples the dialling side,
  which closes itself, and quinn's `closed()` resolves on the local close before the close packet is sent, so that one packet can
  leave after the row. A gate step failing about one run in three would stop every later gate on `claude/release-v0`. Fix: the test
  now asserts the row within one packet and one MTU of the final counts (never above); the ADR's added clause says the same. After:
  **0 of 40** runs fail; mutants killed: `closed` never set, `sent_bytes` from datagrams, the close not awaited (the 10 s timeout),
  `sent_bytes` 2 000 B short. On the server's own sessions the peer usually closes; RFC 9000 §10.2.2: "An endpoint that receives a
  CONNECTION_CLOSE frame MAY send a single packet containing a CONNECTION_CLOSE frame before entering the draining state" and
  "an endpoint in the draining state MUST NOT send any packets", so there too the row can miss one packet at most (*theory*).
* **M1 (major, open; for HOST-ARMS, which writes the measuring job).** A client that exits without a clean close leaves its session
  open until the idle timeout: on loopback, **3 of 5** `native-fill` sessions wrote their closing row only at t = 30 s, with 30
  periodic rows of idle tail before it (*measured*, the `-stats` image here). `lab-host.md` §5 says "a measuring job collects after
  its run": collected at once, those sessions' totals are missing and land in the next collection, or are lost when the container is
  recreated. The job should collect no sooner than the idle timeout plus one interval after its last client exits, or count the
  sessions still open. Whether Chromium closes cleanly when the check's page ends is *not measured*.
* **m1 (minor).** No reader filters `closed`, though the ADR now says a loss classifier reads only periodic rows: `lab/phone/losses.py`
  gains (its last row a session is now the totals), but `lab/phone/link.py`'s `sending()` takes the closing row's short last
  interval as a rate sample, which can raise `peak_mbit`, and divides by zero if the close falls in the same millisecond as the last
  periodic row (*theory*, not run). One line: drop `closed` rows in `sending()`.
* **m2 (minor).** On SIGTERM `main` returns once `run_server` does, so sessions live at a redeploy leave no closing row (*theory*, read
  from `server/src/main.rs`). If HOST-ARMS switches arms by recreating the servers, it collects before each switch.
* **n1.** HOST-SERVER-STATS' status file stamps heartbeats to 05:16 UTC while its commits end at 04:08 UTC: a session clock ahead of
  the ledger's, harmless for a done row.
* **n2.** `lab-host.md` §5: "the product's tag never carries it (the gate's absence check)": the absence check reads a local build;
  what keeps the product tag clean is `image.yml` pushing it before the `-stats` build. True, but by the workflow's order.

**Checked and holding**: the `-stats` image **builds** from the Containerfile as `image.yml` builds it (1 min 56 s, this container,
`REGISTRY=mirror.gcr.io/library`, the proxy's CA as `BUILD_CA`); with `compose.stats.yml` its sampler writes to the container's
`/tmp` and `path-stats.sh` collects it (2 sessions, 2 closing rows; a second collection took only the new rows; the renamed copies
stay); the health probe makes no rows (its ALPN is turned away before the sampler); the overlay merges, and `exact` stays behind
`--profile pair`; `runner_test.py` passes; the two server tests and the whole `--features telemetry` suite pass after the fix.
**Not checked**: a WebTransport session from a browser (the run used the native client over raw QUIC, `--raw-quic` added for it);
anything on the lab host; the workflow on GitHub.

## Result

* **One blocker, fixed** (B1: the new test failed 9 of 30 runs; now 0 of 40, mutants killed); its re-review is
  HOST-SERVER-STATS-FIX-REVIEW. **One major open** (M1: collect after the idle timeout), for HOST-ARMS' job; two minor, two nits.
* The deliverable works: the `-stats` image builds, samples and is collected, end to end in a container.
* **Fixtures and limits**: this cloud container (4 cores, loopback, Docker 29.9.3 started here); the server's 4-frame test fixture
  and `us_cine_smoke`; the native client over raw QUIC, 8 sessions; no browser, no host, no real path.

**For the owner, in plain words.** The server recorder built for the lab host works: I built its image, ran it, opened sessions and
got their lines back with the collecting script. One of its two new tests failed about one run in three, because the side that
hangs up sends one last small packet just after its final line is written; that would have made the release branch's checks fail at
random, so I corrected the test (and the note) to allow that one packet. One thing for the measuring jobs to respect: when a client
disappears without saying goodbye, the server only notices after 30 seconds, so a job must wait that long before collecting the
lines, or the sessions' totals come in the next batch. Nothing to decide.
