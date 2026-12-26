# ADR: server telemetry — a product seam and a lab wrapper

**Status:** accepted (amended 2026-09-05; `ack_us` considered and not taken 2026-09-06; corrected
2026-09-26 to the read path as it ships; steps `read` / `write` and row v3 2026-10-04) · **Tags:** telemetry, server  
**Decides:** Decision C — the lab wraps the product's **steps**, not call-site closures; the story is
a trait default. Supersedes the inline `FrameSink` / `RecordedSink` hooks and the `server_work_us`
field, whose name is not to be revived.  
**Client side:** [`telemetry-instrument-clients-from-outside.md`](telemetry-instrument-clients-from-outside.md).

Frame-pipeline timing, product code off by default since 2026-12-22 (the owner; its crate `server/telemetry/`, lab-only before). **A default build contains no telemetry code**, and
`server/scripts/check_telemetry_absent.sh` proves it (§Absence).

## Context

The session loop used to mix product work with timing: hollow hooks, closures, or a lab `serve_one`
that restated the product story. The seam below keeps the story in one place and the timing outside
it.

## Decision

| Layer | Where | Type | Responsibility |
| --- | --- | --- | --- |
| App seam | `server/src/transport/pipeline.rs` | trait `FramePipeline` + `ProductPipeline` | read → write, or refuse |
| Lab wrapper | same file | `RecordedPipeline<P>`, `#[cfg(feature = "telemetry")]` | stamp at each step's entry, delegate |
| Recorder | `server/telemetry/` (the crate the `telemetry` feature adds; `crate::record` in the server) | `Tap`, its sink and report, path sampling, `cc_trace` | the rows, the report, the controller trace |
| Wire seam | `server/src/transport/link.rs` | `Link` | open the media path; write envelopes and refusals; `finish` the session |

**The trait default `serve` owns the story**, written once; implementors override steps, never
`serve`. The session loop calls only `serve`, `refuse` and `finish` on a generic
`P: FramePipeline`, so it carries no telemetry token and no enum match per call.

**`ProductPipeline`** holds the `Arc<FrameStore>` and the session's `Link`, its one writer. `read`
looks the frame and the planner's names up in the index, which cannot fail (the planner refuses an
out-of-range frame, fill or name before `serve` is called), and returns the frame's bytes from the
reader `Next` names, the next frames' reads started underneath ([`disk-access.md`](disk-access.md)).
`write` hands them to the `Link`. A failure of either ends the session. `Step::Refuse` is the only
caller of `refuse`, which writes a `FrameError` on control.

*Amended 2026-10-04.* The steps were `prepare` → `locate` → `send`: `prepare` did nothing, `locate`
was the index lookup, and `send` read and wrote together, so a slow frame's row could not say
whether the disk or the wire was slow.

*Corrected 2026-10-04.* Until then `locate` refused a frame out of range too, a second refusal path
beside the planner's, and the loop also called `note_fill` to count `fills=`; a fill's first frame
now says so in `Next::Fill { first }`.

*Corrected 2026-09-26.* Earlier text here said `prepare` pre-faulted the frame's pages on a
`spawn_blocking` hop and that `locate` returned a `Bytes` view of the mapping (amended 2026-09-09).
Both describe the mapping build. The read path that replaced it reads inside `send`; `--prefault`,
which parsed and did nothing, is removed.

**`RecordedPipeline<P>`** wraps any `FramePipeline` and holds a live `Tap`. It is constructed only
when `Tap::for_session()` returns `Some`, and does not override `serve`. It is generic, so it cannot
reach product fields. A refusal is the planner's only, so `Tap::emit_refused` opens a row of
its own with neither stage. *Corrected 2026-10-03:* the planner's refusal used to emit a row
carrying the previous frame's index, ordinal and times, and `rows_closed` ran ahead of
`rows_opened`.

**Clock model.** `begin_frame` at `read` entry, the read boundary at `read` exit, the emit after
`write`; each stamp closes the previous stage, so the chain is contiguous. Three `Instant::now`
reads on the happy path (four before 2026-10-04); integer µs.

### Considered and not taken

* **`ack_us`, server-observed delivery (2026-09-06).** In per-frame mode the ack task already awaits
  `uni.finish()`, which in `quinn 0.11.11` resolves only when the peer has acknowledged every byte.
  Built as an `ack_hook` step plus a hook argument on `send`, measured (§Pipeline baseline), and
  withdrawn the same day: every shape puts a telemetry-shaped token in product code. If a
  server-side delivery number is ever wanted, the smallest shape is an optional observer field on
  `Link`'s per-frame `Media`, set only inside the existing `#[cfg(feature = "telemetry")]`
  construction site, taking a clock only when set. Rules then: `null` in shared mode; it is
  delivery to the peer's transport, not its application (ACK delay applies); never evidence in the
  stream-mode question. Until then delivery timing comes from the client report's `last_byte` and
  `lab/window-harness`'s receipt times. Row-file tag 2 stays reserved for it.
* **A `tracing` layer** is the upgrade path if production observability is ever wanted: the same
  frame index, cleaner product signatures, but a per-event cost on the hot path (100–300 ns, an
  estimate, not measured here), per-session state found from the layer, and an absence proof that
  rests on a dependency's static level.
* **External instrumentation (uprobes / eBPF):** needs root and symbols, has no frame index, and
  does not run where lab work runs.

## Turning it on

```bash
cargo build --release -p series-server --features telemetry
WTPACS_TELEMETRY=1 target/release/series-server …
```

| Variable | Default | Effect |
| --- | --- | --- |
| `WTPACS_TELEMETRY` | off | `1` / `true` / `yes` records sessions |
| `WTPACS_TELEMETRY_PATH` | `telemetry-server.json` | the report; rows go beside it as `.rows` |
| `WTPACS_TELEMETRY_SUMMARY_MS` | `5000` (floor 100) | how often the drain rewrites the summary |

The defaults were set on 2026-09-06 without a product answer; change them by env. Every session is
recorded, and the final report is exact and inlines `server_frames` up to 1 000 000 rows
(`INLINE_CAP`, `server/telemetry/src/report.rs`). Both were env variables with no caller, `WTPACS_TELEMETRY_SAMPLE`
and `WTPACS_TELEMETRY_INLINE_CAP`, until 2026-10-03; code:
`git show archive/arms-2026-10-03:server/src/record/tap.rs`.

**Path sampling** rides the same feature on its own switch: `WTPACS_PATH_TELEMETRY=1` appends one
JSON line per connection per `WTPACS_PATH_TELEMETRY_MS` (default 1000, floor 50) to
`WTPACS_PATH_TELEMETRY_PATH` (default `telemetry-path.jsonl`): quinn's cumulative path counters
(RTT, min RTT, cwnd, congestion events, lost packets and bytes, sent packets, the UDP bytes sent with
retransmissions, black holes, MTU), a wall-clock `unix_ms` and a `dropped_since_last`. It exists to tell
congestive loss from exogenous ([`../transport/transport-conclusions.md`](../transport/transport-conclusions.md)).
Its session ids are its own; joining path rows to frame rows needs both switches on.
*Added 2026-12-09:* each session also leaves one row as it closes, `closed: true`, its counters the session's
totals but for the close packet the sampled side sends itself, which can leave after the row (one packet, *measured*
in 9 of 30 test runs; corrected 2026-12-09 by its review), so a session shorter than the interval is no longer missing; a loss classifier reads only the periodic
rows (`closed: false`). The lab host runs it with `lab/host/deploy.sh <commit> stats` and collects it with
`path-stats.sh` ([`../design/lab-host.md`](../design/lab-host.md) §5).
*Changed 2026-12-22 (the owner: no client address in a row):* where the client was is `client_address`, each
distinct address numbered in order of first sight in the process (an IPv4-mapped one counted as IPv4), with
`client_port` and `client_family` (4 or 6); the address itself is never written.

## What a row records

`telemetry-server.json`, `schema: "server-pipeline-v3"`. One `server_frame` row per ask:

| Field | Interval |
| --- | --- |
| `read_us` | `read` entry → the frame's bytes in hand |
| `write_us` | → `Link::send_frame` returned: quinn, or the WebSocket, accepted the frame |
| `serve_us` | `read` entry → row emit, measured on its own clock, not summed |

**Invariant:** `serve_us == read_us + write_us` to within their truncation to µs (0–1 µs).
**Null ≠ 0:** a refused row, and a row whose read failed, export the stages they never finished as
JSON `null`.

**`read_us` is a pipeline stage, not a per-frame disk cost.** It carries the *start* of the next
frame's read (an `RWF_NOWAIT` probe and, on a shortfall, one submit, no wait), and excludes most of
its own frame's read where the frame before started it; over a run its total is exact.
[`frame-framing-and-loop-shape.md`](frame-framing-and-loop-shape.md) §6b.

Also on each row: `session_id`, `frame_index`, `ask_ordinal`, `server_bytes_sent`,
`write_outcome`, `dropped_since_last`, and one field that lets the row be laid beside the client
file by hand (there is no join product):

| Field | Meaning |
| --- | --- |
| `t_serve_us` | serving began, µs since the process's first `Tap` — one axis for every session. Not arrival: an ask may wait behind 8 in the channel and 8 in hand first, so spacing read from it is inter-serve spacing; the client's `serve_plus_rtt` is the queue time |

*Amended 2026-10-04 (v3).* v2 rows carried `prepare_us` and `locate_us` (each ~0: `prepare` did
nothing, `locate` was an index lookup), `send_us` (read and write together, not separable), and
`overhead_us`, which only ever held the stages' rounding, since every stage closed against one
contiguous mark; `locate_outcome` repeated what `write_outcome = Refused` says. `t_ask_us` was
renamed `t_serve_us`: it was always stamped when serving began, never when the ask arrived, which
the old name and the old "ask accepted" here both claimed. Arrival time was considered and not
taken: it puts a telemetry token in the product's `Ask`, the cost `ack_us` was refused for.

`batch_position` and `batch_size` were removed on 2026-10-03: nothing set them past `0` of `1`, and
`request_frames`, the batch they described, left the wire the same day.

The summary carries `series` and `series_frames` (what was served; `stream_mode` until 2026-12-02, when the
shared stream went). One
`server_session` row per session: `t_open_us`, `t_close_us`, `frames`, `bytes`, `refused`, and the
session's own `rows_opened` / `rows_closed` / `rows_dropped`. `summary.integrity` carries the
process-wide counters.

Percentiles are nearest-rank everywhere they are computed (this report, the client report,
`lab/window-harness`); each carries the same N = 20 fixture test. Client and server stage
vocabularies are not unified; that is deferred.

## From the Tap to the files

* **Hot path.** A row is a `Copy` struct pushed into the session's batch. Every 64 rows the batch
  goes to the drain in one `try_send` on the session's own `SyncSender` clone: no process-wide lock,
  and no drain wake per row.
* **Ring.** 4 096 rows, counted as 64 batches. A full ring drops the batch and says so: the next
  row's `dropped_since_last`, the session row and `integrity` all count it.
* **Rows are exact at any scale; the JSON is a summary.** The drain appends every record to
  `telemetry-server.rows` (16-byte `WTPR` header, then 56-byte little-endian records; version 3,
and a file of any other version is refused by its header: v2 has the same record size, which until
2026-10-04 was the only check, refusing 64-byte v1 files by luck) and folds it
  into log-linear histograms. Every `WTPACS_TELEMETRY_SUMMARY_MS` it rewrites the JSON
  (`run_end.event: "run_progress"`) by rename, so a reader never sees half a file and a hard kill
  loses at most the unflushed rows.
* **Final report** (`run_end.event: "run_end"`), written when the last `Tap` drops or at shutdown.
  Under the inline cap it is exact from the row file (`summary.percentile_method: "exact-sort"`)
  and inlines `server_frames`. Above it, percentiles come from the histograms
  (`"histogram-loglinear-1024"`: counts, totals, min and max exact; percentiles at most 0.1 % low,
  exact below 2 048 µs) and `server_frames` is empty.
* **Rebuild offline** was `series-server --telemetry-report telemetry-server.rows`, for runs past the
  inline cap. It reproduced the inline report on the 2026-09-06 smoke run (distributions, frame
  count and rows identical) and had no caller since; removed 2026-10-03, code:
  `git show archive/arms-2026-10-03:server/src/record/report.rs`.

## The tail at SIGTERM

`series-server` handles SIGTERM and SIGINT by calling `record::flush_on_exit`, which writes the
report and waits for the drain. A harvest stops the server this way after every run.

A batch of 64 means a session holds up to 63 rows that have not reached the drain. `Drop for Tap`
flushes them, so a session that **ends** loses nothing. A session still **open** when the process is
signalled never drops its `Tap`, so those rows used to go with the process: silently, as a short
report, which is worse than failing. (*Corrected 2026-09-15:* the brief that asked for this fix said
the sink dropped its buffered tail. It did not; `flush_on_exit` and its test already existed, and
the missing rows had never reached the channel.)

`flush_on_exit` now takes them first. Each session's buffer is shared (`Arc<Mutex<Batch>>`) and
registered weakly when the `Tap` is made, so a shutdown can take a buffer from outside the session's
own task, which is the only way an open session's tail survives. Order matters: the buffers are
taken while a sender still exists, before the sink is shut down.

**Bounded.** A buffer its own task is holding right now is retried until a 50 ms deadline and then
skipped, so a shutdown never waits on a session. Skipping loses that one session's tail, which is
what used to happen to every session. A test holds a buffer and asserts the take returns anyway;
removing the deadline hangs it.

**What it costs.** One uncontended mutex per row, where there was none: **12.41 ns per row against
0.91 ns for a bare push, slower in 10 of 10 interleaved rounds** (container-measured). Against a
`serve_us` of tens of µs that is around 0.03 %, paid only in the telemetry build. The lock is per
session and contended only by the shutdown walker, once.

## Harvest

`lab/scripts/verify_e2e.py --telemetry` drives the browser client and the server together and
writes **two independent files** per run, plus the server's rows:

| File | Source |
| --- | --- |
| `telemetry-client.json` | the page's `window.__wtpacsTelemetry` ([client ADR](telemetry-instrument-clients-from-outside.md)) |
| `telemetry-server.json` | the server `Tap` |
| `telemetry-server.rows` | every server record, exact; the summary's source |

```bash
lab/scripts/verify_e2e.py --telemetry --cell ondemand --depth 1 --n 320   # the control
lab/scripts/verify_e2e.py --telemetry --cell ondemand --trace /lab/traces/live_cell_scroll.json
lab/scripts/verify_e2e.py --telemetry --cell fill
lab/scripts/verify_e2e.py --telemetry --cell fill --wt-url wss://… --cert-sha256 <sha256> --frames 320
```

Flags: `--cell {ondemand,fill}`, `--depth D` (on-demand asks in flight; `1` is the control),
`--n N` (steps; default one pass over the series), `--trace URL` (a `lab/traces/*.json`: its
`steps[].frame` and `step_interval_ms`), `--interval-ms`, `--harness ts` (the default and the only
variant `--telemetry` records; another is refused), `--stream-mode {shared,per-frame}` (default
`per-frame`), `--repeats N`, `--allow-void`. `--wt-url` skips the local server: a client-only harvest.

Output goes to `.local/measurements/<stamp>-…/`. Each run folder holds `run.json` (variant, stream
mode, cell, depth, schedule, series, git sha, Chromium version, the shell's JS-heap and WASM-memory
samples, the server banner) beside the reports. A client report that is not `integrity.valid` is
written as `telemetry-client.VOID.json` and fails the harvest unless `--allow-void`; on a local run a
missing server report always fails it. The harvest restarts the server for every run, so each run
has its own report.

**The shell** (`lab/harness/shell.js`, loaded by `cell.html`) runs every cell over the downloader;
with `telemetry=1` the recorder sits in the downloader's worker as its transport and the page harvests
it over a `BroadcastChannel` before closing (the recorder's wrapper stamps `gesture` when an ask
leaves). The shell keeps `D` asks in flight (never the same index twice), touches every 4 KiB of each
codestream so the copy is real, and ends with `run_end`, the harvest, the client's `close()` and
`window.__wtpacsDone`, which is what the harvest waits on. The `session.close()` matters: headless Chromium does not close a WebTransport session on
page close, so without it the server saw only the 30 s idle timeout and the server report was
missing from every run (found 2026-09-06).

**Known defect, not fixed: one recorded run per server process.** When the last `Tap` drops, the sink
shuts down; the next session starts a new drain, whose `File::create` truncates
`telemetry-server.rows`. The report after a second sequential session carries only that session's
rows while `integrity` counts both (2 907 rows opened, 1 441 in the file), and the first session
cannot be rebuilt offline. Every harvest driver starts one server per cell or per run, so no number
on file is affected. The fix proposed: open the row file once per process, and on the last `Tap`
write a `run_end` report but keep the channel and the file.

## Absence

```bash
server/scripts/check_telemetry_absent.sh
```

Builds the default release binary, then fails if `nm` finds `record::{tap,sink,report,rows}`,
`Tap::for_session` or the stage names; if the data section holds a report literal
(`percentile_method`, `histogram-loglinear`, `server-pipeline-v…`, `WTPACS_TELEMETRY…`); or if
`cargo tree` shows telemetry on the default graph. `scripts/gate.sh` runs it with the client's
check; `--quick` skips both, because this one needs a release build (≈ 75 s cold). The gate also
runs the server's tests under both feature sets.

The `cfg` forks sit at construction and shutdown only: `set_run_meta`, the path sampler's spawn and
the `Tap::for_session` match in `transport/server.rs`, and `flush_on_exit` in `main.rs`. None is per frame.

## What it costs

In the telemetry build, measured 2026-09-06 (§Pipeline baseline): **+0.3 to +2.1 % server CPU**
over the serving path at 1–32 sessions, throughput inside run-to-run spread, the recorder's own
share of `serve_us` (v2's `overhead_us`) 1 µs p50. Peak RSS 4–10 MB above telemetry off (six histograms then, four since v3,
the 1 MB row-file write buffer, the exit-time re-read for inlined frames), none of it per row; a
recorded session's recorder ≈ 3 KB. The SIGTERM lock adds ~11 ns per row (§The tail at SIGTERM).

**Row v3 against v2** (2026-10-04, a 4-core cloud container, not the workstation: a tie on that
host, nothing more). `lab/scripts/telemetry_e2e_baseline.sh` with `DEFAULT_TELEMETRY=1`, so both
variants record: the build before the change against it, per-frame streams, depth 4, six interleaved
pairs at 1, 4 and 16 sessions. Server CPU per frame, paired median: −2.2 %, −1.0 %, −0.4 %, with the
new build lower in 5, 4 and 4 of 6 pairs; no harness failed.
In the default build: nothing, by §Absence.

## Pipeline baseline, 2026-09-06

The scale review behind the pipeline above. Target: thousands of concurrent viewers on one server
and multi-gigabyte series, with the product path knowing nothing of telemetry and the output
exact (rows are streamed, never sampled away; a summary may be approximate when it says so and
the rows allow the exact one). All numbers are container-measured on a 4 vCPU / 16 GB VM,
localhost, unshaped, CPU shared between server and harnesses: relative comparisons between variants
measured the same way, nothing absolute. Trees: *locked* (`64e2c0a`, a process-wide lock per
row), *head* (`78537c5`, an owned sender, one `try_send` per row) and *batched* (the shape above).

```bash
lab/scripts/telemetry_bench_matrix.sh     # emit seams and drain shapes, no network (lab/telemetry-bench)
lab/scripts/telemetry_e2e_baseline.sh     # series-server off vs on, N window-harness sessions
lab/scripts/telemetry_kill_test.sh        # SIGKILL mid-run: rows and timer summary survive
```

**Emit, per row on the emitting thread** (microbench, ring 4 096, batch 64):

| Load | locked | head | batched |
| --- | --- | --- | --- |
| busy, 4 / 16 / 64 producers | 7.1 / 10.2 / 11.6 µs | 358 / 125 / 149 ns | 17 / 23 / 33 ns |
| paced, 16 sessions, 150 k rows/s (≈ 5 000 viewers at 30 fps) | 67–78 µs | 33.7 µs | 0.24–0.5 µs |
| paced, 1 session, 10 k rows/s | 12.2 µs | 13.5 µs | 0.37 µs |

Removing the lock removed the contention; the 12–13 µs that remained was the drain wake, since
every `try_send` into an idle bounded channel unparks the drain thread. Batching amortises it over
64 rows. Drops were zero in every paced run.

**Drain shape** (the bench's rows are 36 B; the product's records are 64 B): holding every row and
pretty-printing at exit took 728 MB RSS, 28.5 s and a 3.3 GB JSON at 10 M rows. Streaming to the
row file held 3.7–3.8 MB RSS from 1 M to 100 M rows, exited in 0.27 s at 10 M (8.5 s at 100 M),
and rebuilt exact percentiles offline in 0.63 s / 79 MB peak at 10 M (11.2 s / 766 MB at 100 M).
Histogram and exact percentiles were identical on the synthetic distribution.

**End to end, telemetry off → on** (per-frame mode, N `window-harness` sessions saturating at
depth 4, `queue_large` fixture ≈ 50 KB frames, medians of 3):

| N | ΔCPU locked | ΔCPU head | ΔCPU batched | batched `overhead_us` p50 |
| --- | --- | --- | --- | --- |
| 1 | +14 % | +6 % | **+0.3 %** | 1 µs (head ≈ 27) |
| 4 | +11 % | +5 % | **+1.5 %** | 1 µs (head ≈ 33) |
| 16 | +5 % | +2 % | **+1.0 %** | 1 µs (head ≈ 12) |
| 32 | +4 % | +4 % | **+2.1 %** | 1 µs (head ≈ 14) |

Drops zero in every cell. Aggregate throughput falls from 16 to 32 sessions on every tree because
the harness processes saturate the four cores, not the server; nothing is claimed past 16.

* **`prepare_us`**, on that mapping build, was 60–70 µs a frame with one session and 111–121 µs at
  16–32, while `locate_us` was 0: the per-frame `spawn_blocking` prefault round trip, not page
  faults, and about a fifth of the default server's CPU on a fixture whose pages were always
  resident. Handed to the disk track, which removed the hop on 2026-09-04 and reads the frame inside
  `send` instead ([`disk-access.md`](disk-access.md)). `prepare_us` and `locate_us`
  have read ~0 since; a trace showing either high is a trace of an older build.
* **`ack_us`**, on the withdrawn build: 0.45 ms p50 with one session on localhost, growing to
  4–10 ms at 16–32 as the harness processes starved for CPU before acknowledging.
* **Kill** (one saturating session, summary timer 1 s, `SIGKILL` after 4 s): the row file held
  10 304 records and the last timer summary covered 5 152 frames. Before, the same kill left nothing.
* **Slow clients** (16 sessions, depth 64, reads paced at 2 Mbit/s each): peak RSS 63.1 MB with the
  default 10 MB send window, 41.2 MB with `--send-window-bytes 1000000`, ≈ 1.4 MB a session. The
  send window is the memory lever under slow clients; a production value is a capacity decision
  from the link's BDP.

The same review capped a wire-supplied FoD length at 4 MiB (`MAX_FOD_LEN`), which had let any
client make the server allocate 4 GB. *2026-10-16:* the cap is now 64 KiB, and the WebSocket's frame cap with it
([`../WIRE.md`](../WIRE.md) §FoD messages). **Not measured:** `write_us` (v2's `send_us`) under real flow
control on a shaped link.

## Read as product code, 2026-12-22

The crate moved from `lab/` to `server/telemetry/`, still behind the off-by-default `telemetry` feature (the owner,
2026-12-22). Read once against `CLAUDE.md`: what each output's last user is, from `git grep` of its switch and its
fields at the move. Nothing was removed; each proposal waits on the owner.

| output | switch | its users at the move | proposal |
| --- | --- | --- | --- |
| controller trace, a row per batch of ACKs (`cc_trace.rs`, `Row`) | `WTPACS_CC_TRACE` | the AV1 delivery runs, `lab/av1/delivery/total-time/run.mjs` and `top-first/run.mjs` (their `pacing`, `delivered`); phone sitting C (`lab/phone/link_facts.py`: `delivered`, `in_flight`, `lost`, `srtt_us`, `min_rtt_us`, `unix_ms`, `rtt_latest_us`, `in_flight_at_send`, [`../../lab/phone/README.md`](../../lab/phone/README.md) §Sitting C's facts); unset on the 2026-11-11 phone run ([`../devices.md`](../devices.md)) | keep while sitting C is owed; then as before, remove `Row` and its switch once neither the AV1 line nor the phone owes a rerun |
| congestion events (`cc_trace.rs`, `Loss`) | `WTPACS_LOSS_TRACE` | phone runs (`lab/phone/losses.py`: `rtt_latest_us`; [`../transport/network-mode.md`](../transport/network-mode.md) §3) and the loss classifier's rig (`lab/loss-class/run.py`: `now_ns`, `sent_ns`, `persistent`) | keep; `now_ns` and `sent_ns`, the `CLOCK_MONOTONIC` join with `link_impair.py --drop-log`, have only the classifier's rig as user: drop them with that rig |
| path rows (`path.rs`) | `WTPACS_PATH_TELEMETRY` | the network-change tools (`handover.py`, `losses.py`), `lab/host/compose.stats.yml`, `deep_queue_cells.sh` | keep: the product's view of a migration, now with no client address (§Turning it on) |
| frame and session rows, the row file, the report (`tap.rs`, `rows.rs`, `report.rs`, `sink.rs`) | `WTPACS_TELEMETRY` | the downloader's cells (`lab/harness/`), `verify_e2e.py`, `telemetry_e2e_baseline.sh`, the window harness's join on `ask_ordinal` | keep |
| timer summary | `WTPACS_TELEMETRY_SUMMARY_MS` | `lab/scripts/telemetry_kill_test.sh` only, the hard-kill check, which neither the gate nor CI runs | keep (what a `SIGKILL` leaves); run that check in the gate or say it is not owed |

## Consequences

* The session loop has zero telemetry tokens and no enum match per call.
* The lab cannot reach product fields, and there is no duplicated product story in the lab type.
* Two build variants stay alive, both run by `scripts/gate.sh`.
