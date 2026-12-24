# REPORTS-IN-SERVER-BUILD-FIX-REVIEW: findings

Blind review (§Reviews of `docs/queue-measure-2026-12-22.md`) of `claude/reports-in-server-build` `77ada80fa..b2fd25117` (draft PR
795 into `claude/release-v0`), against `docs/queue/REPORTS-IN-SERVER-BUILD-REVIEW/findings.md` and the fix row's brief. Its base,
`claude/release-v0` `8d8f81d40`, is still that branch's tip, so the merged tree is the branch itself. 2026-12-24, this cloud container,
loopback; behaviour only, nothing timed, deployed or merged.

## Each finding (measured here unless marked read or derived)

* **B1 closed.** `server-start.sh` takes unset as `0` (`:7`, `:25`); compose's `server` is the only `VISIT_REPORTS: "${VISIT_REPORTS:-1}"`.
  `docker compose -f deploy/compose.yml --profile pair config`: `exact` has `CLIENT RESTART_AFTER SERIES WT_URL`, `server` has
  `VISIT_REPORTS 1`. `server_start_test.sh`'s new case fails on 77ada80fa's `server-start.sh` ("got '1 /reports', want '0 …key.pem'").
  `compose_test.py`'s new assertion cannot fail on 77ada80fa (compose did not change), so I mutated it: `VISIT_REPORTS: "1"` in
  `exact` → the test fails. Every other caller (gate, CI's Android and browser jobs, `lab/host/deploy.sh`, `lab/release-on-android`)
  sets `0` or goes through compose's `server` (grep), so none changes behaviour.
* **B2 closed.** The dry run ran once and passed ("no visit report sent, both hosts offering them"; OpenJPH 0.31.0 built in scratch at
  its pin `c68064d0e`, the TS client built by its script); `$OUT/reports` empty. Its check run alone fails with a `visits-*.log` present.
* **m1, m2 closed.** Seven mutants, each alone, `cargo test --release --lib -- <filter>`, file restored:

| mutant | caught by |
| --- | --- |
| `Answer::Full` answered 204 | `a_report_past_the_days_cap_is_answered_503` |
| a report's body read with no deadline | `a_report_cut_short_…` ("a body cut short was held") |
| no `header_read_timeout` | `a_report_cut_short_…` ("a head cut short was held") |
| the writer's queue full taken as kept | `a_report_past_the_writers_queue_is_full` |
| eviction keeps the idle, drops the indebted | `past_addresses_the_idle_are_forgotten_and_the_indebted_kept` |
| no eviction | the same |
| `utc` day and month swapped; hour and minute swapped | `utc_names_the_civil_date_and_second` and two more |

* **m3 closed.** `utc` is 4 lines on `time`; `time` moved from dev- to a dependency; root `Cargo.lock` unchanged; `lab/Cargo.lock`'s
  added hyper, hyper-util, http-body, httpdate and atomic-waker are the root lock's versions (read).
* **m4, m5 closed** as worded (read). **m6 closed**: recomputed from `lab/reports-in-server/rows/`: run 1's A2 at 247 and 252 ms
  (rounds 2, 17); at the 260 ms cut 13/18 against 16/36, Fisher two-sided p = 0.082; run 2's fill medians B 269.5, A 274.0 (derived).
* **Nothing else changed** but `lab/Cargo.lock` (needed: the lab crates' `--locked` tests failed since the build) and the line doc.

## Checks

* `cargo test --release --lib` in `server/`: 176 passed, 4 ignored. The four deploy tests pass; `comment_budget.sh` ok; line docs at
  most 12 288 bytes (`release.md`, `transport.md` at exactly 12 288).
* `scripts/gate.sh`: the product part stops at its prerequisites ("missing client/transport/wasm/pkg/transport_wasm_bg.wasm"): the
  WASM target and binaryen are not in this container and a worker installs nothing. `scripts/gate.sh --parts lab,native`: "GATE OK in 206 s", five steps skipped for tools this container lacks (pydicom/numpy/FFmpeg's rate test, netem, the native decode, painter and window checks); the log is `gate.log` here. CI's gate runs on no branch but
  `claude/release-*`, so the product part's first whole run is on the merge.

## Minors (none blocks; for the row that gathers minors)

* **n1. A dead placeholder, as m4 was:** `${VISIT_REPORT}` is no longer in `deploy/nginx/wt-pacs.conf.template` (removed by the build),
  but `deploy/check_equivalence.sh:98` and `lab/page-open/{run,list-click,list-warm,manifest-preload}.mjs` still substitute it (a no-op).
* **n2.** The dry run's "both hosts offering them" is not itself checked: the driver answers the telemetry question no before the
  viewer, so the run shows no report sent, not that the offer appeared (read; as before the build).
* **n3.** The day-cap test names today's file from its own clock; across UTC midnight it would meet another day's file (theory, a
  flake once a day at most).

Ready to merge: `claude/reports-in-server-build`, `b2fd25117`.
