state: done
started: 2026-12-09 06:20 UTC
heartbeat: 2026-12-09 06:44 UTC
by: fT1NKEML
outputs: this file only (claude/work-ledger). No product branch, no PR, nothing merged, nothing run against the host.
## Resume
Claimed. Next: read TRANSPORT-HOST-PROGRAM-REVIEW's findings, TRANSPORT-HOST-PROGRAM-FIX's commits (d123ef75e..979fa23c7) and the program; check B1, M1, m1-m4 closed and nothing else changed.
2026-12-09 06:31 UTC: the fix's diff read (d123ef75e^..979fa23c7: the program, HOST-ARMS's output, its status file only); B1's sources re-read on claude/release-v0 and claude/host-server-stats. Next: `cargo test -p series-server --features "telemetry lab-levers"` on a worktree of claude/host-server-stats (the combination the lab tag needs; the gate builds each feature alone), then the findings.
2026-12-09 06:44 UTC: done, no blocker. Next: nothing for this row; HOST-ASK-QUEUE's added need is met (it still waits on HOST-TOOLS-GATHER).

## Findings

Read blind against the review (`docs/queue/TRANSPORT-HOST-PROGRAM-REVIEW.md`, by sgNyrtqr) and the fix's four commits d123ef75e..979fa23c7 (by
UUgYjXoP); neither is this session's. Sources at origin 06:20-06:44 UTC: claude/release-v0 (`server/src/transport/stream_mode.rs`, `lab_levers.rs`,
`server.rs`, `server/src/main.rs`, `server/Cargo.toml`, `deploy/Containerfile`, `scripts/gate.sh`); claude/host-server-stats at `a37823d16`
(`deploy/Containerfile`, `.github/workflows/image.yml`); RFC 9002 on rfc-editor.org (read 12-09).

**Nothing else changed** (*checked*, `git diff --stat d123ef75e^ 979fa23c7`): three files, `docs/queue/TRANSPORT-HOST-PROGRAM.md` (+7 -5: seven
dated "Corrected 2026-12-09 05:41 UTC (TRANSPORT-HOST-PROGRAM-FIX, <finding>)" insertions; the only deletions are the two line ends the insertions
split, `data."),` and `±3 %`, each still present), HOST-ARMS's output in `docs/queue-2026-12-09.md` (one dated clause inserted, `said which)` kept), and
the fix's status file. Every old text the review named is kept (the withdrawn "+22 % in one `lte-trace` cell", RFC 5681's quote, rank 3's rule).

**B1 closed.** *Read*: `stream_mode.rs` "`#[cfg(feature = "lab-levers")] PerFrameAsksFirst`"; `lab_levers.rs` "//! Levers a deployment never pulls,
compiled only under `lab-levers`." holding `send_window_follows_cwnd` with `conflicts_with = "root"`; release-v0's Containerfile builds `cargo build
--release --locked -p series-server` with no feature; host-server-stats's image.yml builds `SERVER_FEATURES=telemetry`. So the fix's premise is right,
and HOST-ARMS's output now carries the build and a mutated parse test. *Measured here* (a cloud container, debug build, host-server-stats at
`a37823d16`): `cargo test -p series-server --features "telemetry lab-levers"`, a combination `scripts/gate.sh` never builds (it runs each feature
alone, lines 281 and 326), compiles and passes 177 + 7 + 1 + 5 tests, `every_lab_lever_parses_under_its_feature` among them; that binary run with
`--root <dir> --stream-mode per-frame-asks-first` passes argument parsing (it stops later, at the TLS identity), and with `--root <dir>
--send-window-follows-cwnd` is refused: "error: the argument '--root <DIR>' cannot be used with '--send-window-follows-cwnd'". So R is reachable
on the lab tag under the deploy's `--root`; W is reachable only if HOST-ARMS makes the per-series flags usable on the deploy, which the fix states
("W still needs HOST-ARMS's `--root` answer") and HOST-ARMS's output already owns ("made usable on the deploy or the arm refused, said which").

**M1 closed, tightened**: the review asked for an A/A block *or* a paired interval excluding 0; the fix asks for both, a tie keeping the
incumbent, rank 4's absolute deadline exempt (right: it is not a difference). **m1 closed**: the +22 % marked withdrawn with its source, the +12
to +25 % shallow-queue cost named in the theory and as a possible outcome refused by the no-regression clause. **m2 closed**: RFC 9002 §7.3.1
quoted, *checked verbatim* on rfc-editor.org: "While a sender is in slow start, the congestion window increases by the number of bytes
acknowledged when each acknowledgment is processed." **m3 closed**: the LTE-profile form is "a reading, not a decision". **m4 closed**: ports
only if the profile job can match them, else whole egress with results pushed after the removal. n1, n2 left as the fix's Resume says, outside
its brief.

**m-a (minor, for the measuring rows): the host minutes do not count M1's A/A block.** One A/A block "same length as an arm's" adds an arm's
time to each of ranks 1 to 3: *derived*, 60 to about 90, 120 to about 160, 90 to about 135 minutes, about 445 in all against the column's 330.
It still fits the about 42 h from HOST-TOOLS-GATHER's latest (12-10 00:00) to 12-11 18:00 with one row on the host at a time; each measuring
row should state its own minutes with the block.

**n-a**: rank 2 does not say what it runs if HOST-ARMS refuses W (P against R, 9 blocks an arm, about 80 minutes plus the A/A block);
HOST-ASK-QUEUE should say which arms it ran. **n-b**: the B1 line in the frame reads "`deploy/Containerfile` builds with `SERVER_FEATURES`
only" right after naming claude/release-v0, where the Containerfile has no `SERVER_FEATURES` at all; it is claude/host-server-stats's
Containerfile that has it. The conclusion stands either way.

## Result
1. **No blocker. B1 closed**: rank 2's ranked-stream arm R exists on the lab tag the fix asks for (`telemetry lab-levers`, compiled and tested
   here, 190 tests pass, the lever's parse test among them) and parses under the deploy's `--root`; W stays conditional on HOST-ARMS's
   per-series answer, as the fix and HOST-ARMS's output both say.
2. **M1 and m1-m4 closed** against the review, M1 tightened (both an A/A block and a paired 95 % interval); nothing else changed.
3. **m-a**: the A/A blocks raise the program's host time from 330 to about 445 minutes (*derived*), still inside the window; **n-a**, **n-b** as above.
4. HOST-ASK-QUEUE's added need (this row done, no blocker open) is met; it still waits on HOST-TOOLS-GATHER.
5. **Fixtures and limits**: a reading of the plan and its sources, plus one debug build and test run of the server in a cloud container
   (not the image workflow, not the host's image, no Docker build); nothing against the host; R's parse checked, not its behaviour on a link.

**For the owner, in plain words**: the corrected plan for the lab host holds. The second test compares three server behaviours, two of which
exist only in a lab build; I built the server with both lab switches and the telemetry together, which nothing had tried before, and it
compiles and passes its tests, so the lab image the next row builds will have the ranked-stream behaviour. The third behaviour (a send window
that follows the congestion window) cannot be used the way the host starts the server today; the tools row either makes it usable or drops
it and says so. The new rule that every test first measures the wobble with nothing changed costs about two more hours of host time in
total, which still fits before Friday. Nothing to decide.
