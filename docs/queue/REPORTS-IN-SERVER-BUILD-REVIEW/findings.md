# REPORTS-IN-SERVER-BUILD-REVIEW: findings

Blind review (§Reviews of `docs/queue-measure-2026-12-22.md`) of `claude/reports-in-server-build` `77ada80fa` (draft PR 795 into
`claude/release-v0`), against its base `8d8f81d40` (still `claude/release-v0`'s tip, so the merge is the branch itself), the brief
and the design (`docs/adr/telemetry-in-production.md` §10, §10.7). 2026-12-24, this cloud container. Nothing deployed, nothing merged.

## Claims rerun (measured, this container, behaviour only)

* `cargo test --release --lib` in `server/`: 172 passed, 4 ignored (the build's 176).
* `deploy/compose_test.py` OK; `deploy/server_start_test.sh`, `deploy/entrypoint_test.sh`, `deploy/deploy_test.sh`: all pass.
* `scripts/comment_budget.sh` ok; every line doc at most 12 288 bytes on the merged tree (= the branch).
* Lines (`git diff --numstat`, non-test parts): `reports.rs` +177, `websocket.rs` +70, `server.rs` +6, `mod.rs` +1, `Cargo.toml` +3 = +257, as claimed.
* Timing rows recomputed from `lab/reports-in-server/rows/`: run 1 medians and the 13/18 against 17/36 (p 0.145, two-sided
  Fisher) as written; run 2 medians, 33 of 60 against 74 of 120, p 0.42, as written. Protocol `49dd6477d` (02:39) before run 1's rows
  `f8c52d05b` (02:41); run 2's rule pushed with run 1's rows before run 2.

## Mutants (my own, each alone, `cargo test --release --lib -- <filters>`, file restored)

| mutant | result |
| --- | --- |
| a burst of `BURST + 1` | caught (`an_address_sends_a_burst_then_one_each_period`, the listener's 429 test) |
| no `MAX_FOD_LEN` on the upgraded socket | caught (`a_websocket_frame_over_the_cap_is_refused_at_its_header`) |
| `Answer::Full` answered 204 | **survived** |
| a report's body read with no deadline | **survived** |
| no `header_read_timeout` | **survived** (hyper's own 30 s default then stands, theory) |
| the writer's queue full taken as kept | **survived** |
| the rate's eviction keeps the idle and drops the indebted | **survived** |

## Blockers

**B1. The exact server keeps reports too, where no switch reaches and nothing reads them.** `compose.yml`'s `exact` service (profile
`pair`) runs the same entrypoint, `server-start.sh`, with no `VISIT_REPORTS` in its environment (read: `docker compose --profile pair
config` gives it `CLIENT RESTART_AFTER SERIES WT_URL`) and the host's certificate at `/supplied`. `server-start.sh` takes an unset
`VISIT_REPORTS` as 1 (`${VISIT_REPORTS:-1}`), so the exact server starts with `--reports /reports` and writes `reports_url`
`https://DOMAIN:4434/visit-report` into its transport file: `server_start_test.sh`'s own case "the server takes the supplied
certificate ... and keeps the visit reports" is exactly that environment (measured, passes). Its `/reports` is the image's folder
(`Containerfile`: `install -d -o 10001 ... /reports`), not the `visit-reports` volume (`compose_test.py` asserts exact mounts none),
so reports POSTed to TCP 4434 from anywhere land in the container's writable layer, up to 64 MiB each day, read by no one, kept until the
container is recreated, and a host's `VISIT_REPORTS=0` does not reach it. The page sends nothing there today (`viewer.js:76` takes the
delivery's transport, not the pair's; read), so no reader's report is lost: what is wrong is a receiver open on the host's port that the
owner's switch does not close. *Simplest fix by design:* `server-start.sh` keeps reports only when asked, `${VISIT_REPORTS:-0}`, the
`server` service's `VISIT_REPORTS: "${VISIT_REPORTS:-1}"` being the one place that asks; `server_start_test.sh`'s supplied-certificate
case then shows no `--reports` unset and `--reports` with `VISIT_REPORTS=1`; `compose_test.py` asserts exact has no `VISIT_REPORTS` of 1.
Removes: a receiver nobody asked for. `docs/defaults.md`'s `VISIT_REPORTS` line says unset is off at the script, on in compose.

**B2. The phone harness's dry run no longer starts.** `lab/phone/viewer_cells_dry.sh:104,115` pass `--visit-reports` to
`server/dev-server.py`, whose flag this branch removed: `dev-server.py: error: unrecognized arguments: --visit-reports` (measured), so
both hosts exit at once and the run cannot reach its check that no report arrives (`:139`, and `lab/phone/README.md:153` says so).
*Simplest fix:* each WebSocket server of the script started with `--reports "$OUT/reports"` and its transport file naming
`reports_url`, the two `--visit-reports` dropped, the check made "`$OUT/reports` holds no `visits-*.log`"; the README's sentence moved
with it; the script's dry run rerun once (its prerequisites, as its README names them).

## Minors (each closed by the fix row: the same branch, small)

* **m1. The deadline on a report's body and on the request's head are untested** (two survivors above). One test: a `POST` whose
  head or body stops short is closed by `HANDSHAKE` (10 s; a lab-short deadline is not offered, so the test waits it or the constant is
  passed in).
* **m2. Three answers no test sees:** 503 at the listener (`Full`), a full writer queue, the rate's eviction at `ADDRESSES`. A unit
  test each of `take` with the queue full and of `in_rate` past `ADDRESSES` indebted addresses; the 503 at the listener by the day's cap.
* **m3. The simpler form: the civil date by hand.** `time` 0.3.55 is already in the server's tree (`cargo tree -i time`: through
  `x509-parser`, `wtransport`); `OffsetDateTime::from(SystemTime)`'s `date()` and `time()` give the day and the second in about 3 lines
  in place of the 13 of `utc` and its century test. Add it as a direct dependency with no new crate in the lock.
* **m4. A dead name:** `deploy/check_equivalence.sh:45,50` still hash `visit-report.conf`, removed; with no `pipefail` both sides
  print an error and still compare equal (read), so the check passes but says "No such file" on every run. Drop the name.
* **m5. Stale docs:** `docs/surface-census/wire.md:89` (the `GET 204 / POST` row of `visit-report.conf`), `docs/paths-inventory.md:68`
  (`offered()`, "installs no receiver"). Corrected in place.
* **m6. The timing page:** run 1 says the fills fall in two modes "with nothing between", but A2 has 252 ms (round 17, read);
  and run 2's verdict should say that run 1's median rule, applied to run 2, also reads within (B 269.5 against A 274.0, recomputed),
  so the rule written after run 1 did not decide it. Wording only.
* Not a finding: the rate map can pass `ADDRESSES` while every address is in debt (theory: an IPv6 /48 gives 65 536 /64s), each
  request then scanning it; bounded by the 150 s a debt lasts and the admission bound. Named, nothing to do now.

## What holds

The design is built as reviewed: one hyper parser for the upgrade and the `POST`; the origin rule the session's; a report's answer
closes its connection; the typed check keeps a reordered report nginx dropped; the day file needs no rotation; nginx's receiver, its
regexes and tests are gone; the page offers only where `reports_url` is named; `WEB_HOST_NETWORK=1` is off by default; the listener on
hyper within the floor over 60 interleaved rounds (loopback, tiny frames). The change-over steps and "a page older than the server loses
no report" hold as read (`location / { return 404; }` answers the old `GET`).

Not ready to merge: B1, B2. Fix rows appended: REPORTS-IN-SERVER-BUILD-FIX and its review.
