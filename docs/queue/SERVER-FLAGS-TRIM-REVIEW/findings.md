# SERVER-FLAGS-TRIM-REVIEW: findings (2026-12-23)

Blind review (this session wrote none of the work) of `claude/server-flags-trim` at `1793b2742` (draft PR 689 into
`claude/release-v0`, base `524e57ed0` = the release branch's tip), against SERVER-FLAGS-TRIM's brief and plan
(`docs/queue-measure-2026-12-22.md`) and §Reviews. Fixture: one cloud container (Linux, no IPv6, no wasm-pack); behaviour
only, no times.

## Verdict

No blocker. **ready to merge: claude/server-flags-trim, 1793b2742** (not merged here, by the row).

## The brief, item by item (measured here)

1. `--send-window-bytes`, `--initial-rtt-ms` are `LabLevers` fields; `TransportTuning`'s two fields are `#[arg(skip)]` and
   `lab_levers::apply` carries them in. Default build refuses both (`the_default_build_refuses_every_lab_lever`);
   lab build parses them, they reach the tuning and its banner (`lab_lever_send_window_and_initial_rtt_reach_the_tuning`).
   A lab build started as `run_wire.sh` starts it (`--send-window-bytes 2000000 --websocket`) logs the lab warning,
   `send_window=2000000` in its banner, and `ready`. Every caller in the tree that passes either flag builds with
   `lab-levers` (`run_wire.sh`, `controller_cells.sh`, `lossy_link_levers.sh` already did) or names a prebuilt lab binary
   (`asks-first/run.mjs`, `telemetry_e2e_baseline.sh`). No deploy file passes either flag (`git grep`).
   Absence check: the branch's `check_telemetry_absent.sh` on the parent's release binary prints
   `FAIL ... initial-rtt-ms send-window-bytes`; on the branch's, `OK`. The brief named `scripts/check_lab_absent.sh`;
   that script checks lab sources and modules, not flags, and the lever greps live in `server/scripts/check_telemetry_absent.sh`:
   the work's placement is the right one.
2. `series-probe`'s timeout a 1.5 s constant; `server/tests/probe.rs` drops `--timeout-ms`; compose's healthchecks never
   passed it.
3. carrier `--cert-pem`/`--key-pem`; README follows; no deploy file runs the carrier.
4. `pub` narrowed: `transport` private (crate root re-exports what `main.rs` uses), `series_tree`, `frame_pool`,
   `FILL_WINDOW` `pub(crate)`, `study_db::SCHEMA` private, `AdmissionLimits` re-export gone. The census's two exceptions
   re-checked: `fod::MAX_FOD_LEN` made private fails `series-server`'s lib with E0603; `ReadStats` is what
   `lab/container-bench` reads through `stats().misses`. Log targets (`series_server::transport::*`) are module paths and
   unchanged by visibility.

## Claims rerun (measured here)

* `cargo test -p series-server`: default 170+7+1+5 pass; `lab-levers` 178+8+1+5; `telemetry` 176+7+1+5; `lab-classify -- classify`
  and the image's features (`telemetry lab-levers lab-classify lab-frame-cache`) `-- lab_lever` pass. `carrier`, `study-db` pass.
* `cargo check` `--no-default-features`, `cert-compression`, `lab-frame-cache` `--all-targets`: no error; warnings identical to
  the parent's in four feature sets (one pre-existing each).
* `cargo build --workspace --all-targets --exclude from-parser` and `lab/`'s workspace build: green. `from-parser` needs
  `libopenjph.so` (`ingest/tools.sh`), absent here; the branch does not touch `ingest/`.
* `scripts/comment_budget.sh`: ok. `scripts/gate.sh --quick --no-browser` stops at its WASM prerequisite here, as the
  work's did (`gate.log`); CI shows no check run on `1793b2742`.
* Not rerun: `run_wire.sh`'s browser arms (unbuilt bundles).

## Mutants redone (measured here)

| Mutant | Killed by |
|---|---|
| M1 `apply` drops the send-window carry | `lab_lever_send_window_and_initial_rtt_reach_the_tuning` |
| M2 `apply` drops the initial-RTT carry | the same |
| M3 `send_window` back to `#[arg(long = "send-window-bytes")]` | `the_default_build_refuses_every_lab_lever` |
| M4 probe timeout 6 s | `the_probe_fails_while_the_server_hangs` |
| M5 carrier `alias = "cert"`/`"key"` | `the_pem_flags_are_the_server_s_names` |

## Minor, none blocking

* **n1** `server/Cargo.toml`'s `lab-levers` comment names four flags of ten; stale before this change (it was eight) and
  outside the brief. Nothing to be done in this row: the comment ends with its pointer to `server/README.md`, which lists
  all ten correctly.
* **Simpler form looked for.** `apply`'s `tuning.x.or(lab.x)` could be `= lab.x` (the parsed tuning is always `None`), but
  `.or` keeps a programmatic tuning (the tests') and costs nothing: no change asked. Moving the two fields out of
  `TransportTuning` would split the one place quinn's config is built: not simpler.
