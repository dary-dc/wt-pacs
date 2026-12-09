# HOST-SERVER-STATS-FIX-REVIEW

state: done
started: 2026-12-09 05:46 UTC
heartbeat: 2026-12-09 05:50 UTC
by: CTeqEhwF
outputs: this file; claude/host-server-stats a37823d16 (the transport line only); no PR (none named), nothing merged
## Resume
2026-12-09 05:46 UTC: claimed. Next: read c47ffceea and a5d42aab1 on claude/host-server-stats against badd75039; run the test 30+ times; re-run the review's four mutants of lab/server-telemetry/src/path.rs; check the doc's clause.
2026-12-09 05:48 UTC: the telemetry test binary built at c47ffceea's branch head a5d42aab1 (49 s); `a_session_shorter_than_the_interval_leaves_its_totals` 40 of 40 pass, its sibling 30 of 30. Running: 30 runs under load, then the review's four mutants of path.rs. If stalled: `cargo test -p series-server --features telemetry --no-run` in a worktree of claude/host-server-stats, then the loop.
2026-12-09 05:50 UTC: 30 of 30 under six-way load; the four mutants killed; `cargo test -p series-server --features telemetry` 170 passed; done, no blocker.

## Findings

Read: `c47ffceea` and `a5d42aab1` on `claude/host-server-stats` against their parent `badd75039` (3 files: the test in
`server/src/transport/server.rs`, `docs/adr/telemetry-server-pipeline.md`, `docs/lines/transport.md`; +15 -9). This session
wrote neither the branch nor the fix.

* **B1 closed.** `a_session_shorter_than_the_interval_leaves_its_totals`: **40 of 40** runs pass one at a time and **30 of 30**
  with six copies running at once (*measured*, this container, 4 cores; each run's log reads "1 passed"); its sibling
  `the_close_is_the_last_row_and_the_only_closed_one` 30 of 30. The review's four mutants of `lab/server-telemetry/src/path.rs`,
  re-made here, each fail it: `closed` never set (also fails the sibling: "not one closing row"), `sent_bytes` from
  `udp_tx.datagrams`, the close not awaited (`connection.closed()` replaced by a future that never ends: "the sampler never
  ended" at 10 s), `sent_bytes` 2 000 B short. The whole `cargo test -p series-server --features telemetry`: 170 passed.
* **The doc's added clause is true** as far as measured: the row can miss the close packet the sampled side sends; the
  transport line's "30 s idle timeout" is quinn's default (the server sets no `max_idle_timeout_ms` but in one test), and the
  review measured the closing rows at t = 30 s.
* **Nothing else changed**: the fix's diff is the test's assertions and its doc comment, the ADR's clause and the line doc.
* **n1 (nit).** The struct's doc comment, `path.rs` line 20, still reads "its counters are the session's totals", and
  `lab-host.md` line 173 "its totals at the close"; the ADR now says "but for the close packet". Not wrong for the server's own
  sessions (the peer usually closes), a clause short where the sampled side closes.
* **n2 (nit, *theory*).** The tolerance is "one packet". RFC 9000 §10.2.1: "An endpoint in the closing state sends a packet
  containing a CONNECTION_CLOSE frame in response to any incoming packet that it attributes to the connection." So a side that
  closes while its peer is still sending can send more than one packet after the row. In this test the server has nothing in
  flight 300 ms after the last frame, and 70 of 70 runs held; on a measuring job the closing row can be short by more than one
  packet where the server closes a busy session. A one-packet-short mutant survives by design.

## Result

* **B1 closed, no blocker**: the test passes 70 of 70 runs (40 alone, 30 under load), fails on each of the review's four mutants;
  the doc's clause holds; nothing else changed. Two nits, neither for a fix row.
* **Fixtures and limits**: this cloud container (4 cores, loopback), the server's 4-frame test fixture, a debug build with
  `--features telemetry`; no browser, no host, no real path; 70 runs bound a failure rate only to a few percent.

**For the owner, in plain words.** The previous reviewer found that one of the new recorder tests failed about one run in three,
because the side that hangs up sends one last small packet after its final line is written, and loosened the test to allow that
packet. I checked the loosened test from scratch: it passed every one of 70 runs, including runs with the machine busy, and it
still catches each of the four deliberate bugs it is meant to catch. The recorder's totals at a session's end can be one small
packet short (rarely a few, if the server hangs up on a busy session); that does not change any transport conclusion. Nothing to
decide; the branch is ready for its gather.
