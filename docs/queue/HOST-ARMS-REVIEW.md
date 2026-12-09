state: done
started: 2026-12-09 07:26 UTC
heartbeat: 2026-12-09 07:32 UTC
by: WYUMfvGh
outputs: this file only (claude/work-ledger). claude/host-arms at 91b0b60fe read, not changed; no PR (none named); nothing run against the host, HOST-LOCK not held; nothing merged.
## Resume

2026-12-09 07:26 UTC: claimed. 2026-12-09 07:28 UTC: diff ea2c08082..91b0b60fe read (the five commits after the host-server-stats merge: server, image.yml, gate.sh,
lab/host/arms.*, lab/net-client/{jump.mjs,rounds.mjs,assign.py}, three docs), the runner's limits read in lab/host/runner.py.
2026-12-09 07:32 UTC: done. Next: HOST-TOOLS-GATHER (this review clears claude/host-arms: no blocker open).

## Findings

**No blocker.** The tool does what the brief asks: an allowlist of four flags, ABBA for two arms and a Williams square with its
mirrors for three (`lab/order.mjs`'s rows), a switch log in UTC ms, the deploy put back after a normal end, a failure and the
runner's SIGTERM; the lab tag built with `telemetry lab-levers` and tested from image.yml; W made usable under `--root`; the
runner's stamps and the reader.

*Reproduced here* (a cloud container, debug build, no docker, no host; `arms_test.py`'s fake `docker` as the only compose):
`arms_test.py` 6/6, `assign_test.py` 3/3, `runner_test.py` green; `cargo test -p series-server --features "telemetry lab-levers"`
178 + 8 + 1 + 5 passed; the product's default `cargo check` clean but a pre-existing tokio deprecation; the gate's `sed` reads
`telemetry lab-levers` out of image.yml; `scripts/comment_budget.sh` ok. Mutants run by this review:

| mutant | result |
| --- | --- |
| `conflicts_with = "root"` put back on `--send-window-follows-cwnd` | killed (`lab_lever_arms_parse_under_root`) |
| `cwnd_ahead` without the factor 2 | killed (`..._sizes_itself_to_the_session_s_series_under_root`) |
| `handle_incoming` passes `None` for the window (the wiring, not the helper) | killed (`an_ask_during_a_fill_waits_behind_no_more_than_the_send_window`) |
| arms.py: slot `start` 5 s early; one arm accepted; any value for `congestion` | killed, each |
| arms.py: `if stats:` → `if False:` (no path rows collected) | **survived** (m1) |
| arms.py: no `switches.flush()`; no `--no-deps` | survived (n1) |

**M1 (major, for the measuring rows): one job over 1 MiB of $RESULTS loses everything, the switch log included.**
`runner.py` `result_texts` returns `({}, "$RESULTS holds more than 1 MiB")` when the files sum past `FILES_BYTES`, and
`take` then pushes only `status.json`: no `switch.jsonl`, no path rows, not even `out.txt` (*read*, runner.py lines 162-173,
209-212). With `stats` arms.py adds every slot's path rows to the same $RESULTS. *Derived*: one row a QUIC session a second
(`WTPACS_PATH_TELEMETRY_MS` default 1 000, `docs/adr/telemetry-server-pipeline.md` §Path sampling), about 330 B a row
(lab-host.md §5), so 1 MiB is about 3 000 session-seconds a job, server and exact together: under rank 1's 30-minute runs,
near or over it for a 60-minute job of back-to-back checks (rank 2, split into hour jobs by `MAX_TIMEOUT_S`). lab-host.md states
the 1 MiB for path-stats.sh but not that the switch log shares its fate. Fix options, none applied (not a blocker: a measuring
row can size its job): arms.py stops collecting path rows once $RESULTS nears 1 MiB and says so in switch.jsonl; or each
measuring row states its expected rows against 1 MiB in its protocol (slot count x sessions x seconds) before its first job.

**M2 (major): `stats` is a word the caller must match to the deploy, and a mismatch breaks "put back as deployed".**
`Deploy` adds `lab/host/compose.stats.yml` only when arms.sh is given `stats`. On a `deploy.sh <commit> stats` deploy, an
arms.sh job without `stats` recreates both servers without `WTPACS_PATH_TELEMETRY` for every slot **and for the restore**,
so the sampler stays off for every later job until the next deploy, silently. (The reverse, `stats` on a product deploy, sets
an env var the product image ignores; R and W then fail to parse and the job fails loudly.) Fix sketch: read the running
server's environment (`docker inspect`) or its compose labels for the overlay instead of taking a word; or refuse `stats`
mismatched. Until then: every measuring job passes `stats` exactly when HOST-TOOLS-GATHER deployed with it.

**m1**: the `stats` path (per-slot `slot-<n>-<arm>/` dirs, collection before the next recreate) has no test: the mutant
`if False:` survives all six. A fake `bash path-stats.sh` or a stub in the fake docker would cover it.

**n1**: the `flush()` and `--no-deps` mutants survive; low value. **n2**: `jump.mjs`'s `t0` is read after the synchronous
`dispatchEvent`, so the input handler's own time is outside `jumpMs` (sub-millisecond, *theory*). **n3**: `rounds.mjs`'s stamps
bracket the whole `node` process, Chromium's launch and close included (seconds, *theory*, not measured): conservative, so
more checks are dropped than overlap; a measuring row should choose `slot_s` several times a check's bracket and report
the dropped count (assign.py prints it).

## Result

1. **Verdict: no blocker; `claude/host-arms` at 91b0b60fe may enter HOST-TOOLS-GATHER.** Two majors for the measuring rows
   (M1: a job over 1 MiB of results loses its switch log; M2: arms.sh's `stats` must match the deploy or the restore drops the
   path sampler), one minor (m1: the `stats` path untested), three nits.
2. **Reproduced**: every test green; the lab tag's features read from image.yml; 3 server mutants and 3 arms.py mutants
   killed, 3 survived (m1, n1).
3. **Fixtures and limits**: a cloud container, debug build, no docker daemon and no host: compose behaviour (profiles,
   `config --format json`, `--wait`) is read, not run; the recreate time and the two clocks' offset stay unmeasured, as
   HOST-ARMS says; jump.mjs was not re-run.

**For the owner, in plain words**: the tool that lets one test run compare two or three server settings is sound: it only
accepts the four settings it should, alternates them fairly, writes down when each was live, and always puts the server back.
Two traps for whoever uses it next. First, the lab host refuses to send back any results larger than 1 MB, and if the server's
per-second network rows push a run past that, the log of which setting was live goes too, so the whole run is lost; the next
rows must keep each run small enough, or the tool should stop collecting rows before the limit. Second, the tool must be told
whether the server was deployed with its network recording on; told wrong, it quietly switches the recording off when it puts
the server back. Neither blocks merging the tool. Nothing to decide.
